import unittest
from model_router import evaluate, unique

def row(**overrides):
    data={"id":"example/alpha","declared":["text","code"],"verified":{"text":99},
          "price":{"catalog_zero":True,"attested_at":99},"cooldown_until":0,"outcome":"known"}
    data.update(overrides)
    return data

class RouterTests(unittest.TestCase):
    def status(self,model,task="text",observed=99):
        r=evaluate({"observed_at":observed,"models":[model]},task,100)
        self.assertFalse(r["execution_permitted"])
        return r["records"][0]["status"]
    def test_candidate(self): self.assertEqual(self.status(row()),"ADVISORY_CANDIDATE")
    def test_task_specific(self): self.assertEqual(self.status(row(),"code"),"TASK_UNVERIFIED")
    def test_declared(self): self.assertEqual(self.status(row(),"image"),"UNDECLARED_TASK")
    def test_stale_catalog(self): self.assertEqual(self.status(row(),observed=-21600),"STALE_CATALOG")
    def test_future_catalog(self): self.assertEqual(self.status(row(),observed=101),"STALE_CATALOG")
    def test_stale_evidence(self): self.assertEqual(self.status(row(verified={"text":-4000})),"TASK_UNVERIFIED")
    def test_future_evidence(self): self.assertEqual(self.status(row(verified={"text":101})),"TASK_UNVERIFIED")
    def test_cooldown(self): self.assertEqual(self.status(row(cooldown_until=101)),"COOLDOWN")
    def test_unknown(self): self.assertEqual(self.status(row(outcome="unknown")),"UNKNOWN_OUTCOME")
    def test_zero_without_attestation(self):
        self.assertEqual(self.status(row(price={"catalog_zero":True,"attested_at":None})),"PRICE_UNCONFIRMED")
    def test_paid(self):
        self.assertEqual(self.status(row(price={"catalog_zero":False,"attested_at":99})),"PRICE_UNCONFIRMED")
    def test_duplicate(self):
        with self.assertRaises(ValueError): evaluate({"observed_at":99,"models":[row(),row()]},"text",100)
        with self.assertRaises(ValueError): unique([("id",1),("id",2)])
    def test_unexpected_fields(self):
        with self.assertRaises(ValueError): self.status(row(extra="synthetic"))
    def test_priority(self):
        r=evaluate({"observed_at":99,"models":[row(id="example/a",outcome="unknown"),row(id="example/z")]},"text",100)
        self.assertEqual([x["id"] for x in r["records"]],["example/z","example/a"])
if __name__=="__main__": unittest.main()

