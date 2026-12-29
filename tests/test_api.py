import json
import unittest
from pathlib import Path
import httpx
from backend.main import app

class ApiTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.client=httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url="http://test")
        self.plan=json.loads((Path(__file__).resolve().parents[1]/"examples/demo-plan.json").read_text())
    async def asyncTearDown(self): await self.client.aclose()
    async def test_health_and_openapi(self):
        r=await self.client.get("/health"); self.assertEqual(r.status_code,200)
        self.assertEqual(r.json()["status"],"ok")
        r=await self.client.get("/openapi.json")
        self.assertIn("/v1/simulate",r.json()["paths"])
    async def test_api_repeat_and_scenarios(self):
        a=await self.client.post("/v1/simulate",json=self.plan); self.assertEqual(a.status_code,200)
        b=await self.client.post("/v1/simulate",json=self.plan); self.assertEqual(a.json(),b.json())
        result=a.json(); self.assertEqual(len(result["baseline"]["timeline"]),12)
        self.assertEqual(result["scenarios"][0]["first_deficit_month"],7)
        self.assertTrue(result["scenarios"][1]["feasible"])
    async def test_rates(self):
        r=await self.client.get("/v1/exchange-rates"); d=r.json()
        self.assertEqual(len(d["units_per_usd"]),11)
        self.assertEqual(d["units_per_usd"]["AED"],"3.6725")
        self.assertEqual(d["reference_date"],"2026-12-24")
    async def test_university_catalog_sourced_and_partial(self):
        from jsonschema import Draft202012Validator, FormatChecker
        r=await self.client.get("/v1/universities")
        self.assertEqual(r.status_code,200)
        d=r.json()
        self.assertEqual(d["status"],"verified_partial")
        records=d["universities"]
        self.assertEqual({x["id"] for x in records},{"aus","ku","hwd","aud","uaeu"})
        schema=json.loads((Path(__file__).resolve().parents[1]/"docs/university-record.schema.json").read_text())
        validator=Draft202012Validator(schema,format_checker=FormatChecker())
        for record in records:
            validator.validate(record)
            self.assertTrue(record["tuition"])
            self.assertTrue(record["notes"])
            for cost in record["tuition"]+record["fees"]+record["living_costs"]:
                self.assertGreater(float(cost["amount"]),0)
                self.assertTrue(cost["source_url"].startswith("https://"))
        self.assertEqual([x["amount"] for x in records[0]["tuition"]],["55438","4825","3696"])
        self.assertEqual(records[0]["living_costs"][0]["period"],"per_semester")
        self.assertEqual(records[2]["living_costs"],[])
    async def test_expenses_missing_are_not_zero(self):
        import copy
        for field in ("monthly_living_cost","monthly_transport_cost","monthly_other_cost"):
            for value in (None,"","MISSING"):
                p=copy.deepcopy(self.plan)
                if value=="MISSING": del p["monthly"][field]
                else: p["monthly"][field]=value
                r=await self.client.post("/v1/simulate",json=p)
                self.assertEqual(r.status_code,422)
                self.assertTrue(any(e["loc"]==["body","monthly",field] for e in r.json()["detail"]))
        p=copy.deepcopy(self.plan); del p["tuition_schedule"]
        self.assertEqual((await self.client.post("/v1/simulate",json=p)).status_code,422)
    async def test_explicit_zero_expenses_allowed(self):
        p=self.plan
        for field in ("monthly_living_cost","monthly_transport_cost","monthly_other_cost"): p["monthly"][field]="0"
        p["tuition_schedule"]=[]; p["scenarios"]=[]
        self.assertEqual((await self.client.post("/v1/simulate",json=p)).status_code,200)
    async def test_validation_no_input_echo(self):
        self.plan["initial_savings"]="private-text"
        r=await self.client.post("/v1/simulate",json=self.plan)
        self.assertEqual(r.status_code,422); self.assertNotIn("private-text",r.text)
    async def test_malformed_json(self):
        r=await self.client.post("/v1/simulate",content="{",headers={"Content-Type":"application/json"})
        self.assertEqual(r.status_code,422)
    async def test_body_limit(self):
        r=await self.client.post("/v1/simulate",content=b"X"*262145)
        self.assertEqual(r.status_code,413)
    async def test_cors_local_allowed_other_denied(self):
        headers={"Origin":"http://localhost:5173","Access-Control-Request-Method":"POST"}
        r=await self.client.options("/v1/simulate",headers=headers)
        self.assertEqual(r.status_code,200); self.assertEqual(r.headers["access-control-allow-origin"],headers["Origin"])
        headers["Origin"]="https://untrusted.example"
        r=await self.client.options("/v1/simulate",headers=headers)
        self.assertEqual(r.status_code,400); self.assertNotIn("access-control-allow-origin",r.headers)
