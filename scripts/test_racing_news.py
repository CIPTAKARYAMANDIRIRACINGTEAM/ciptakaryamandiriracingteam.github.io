import unittest
from datetime import datetime,timezone,timedelta
from fetch_racing_news import classify,merge
class FeedTests(unittest.TestCase):
 def test_categories(self):
  for title,cat in [
   ("Jadwal Drag Bike Kejurnas","Drag Bike"),("Jadwal OnePrix 2026","Road Race"),("Juara Dunia Moto2 Direkrut MotoGP","MotoGP"),("Bulega di WorldSBK","WorldSBK"),("ARRC Asia Road Racing","Asia Road Racing"),("Jadwal MXGP","Motocross"),("Balap Enduro Nasional","Enduro & Rally"),("Hasil Balap Motor Porprov","Balap lainnya")]:
   self.assertEqual(classify(title),cat,title)
 def test_irrelevant(self):
  for title in ["Promo Motor Listrik VinFast Dijual Mulai Rp 15 Juta","Asia Harley Days Jadi Ajang Reuni Bikers","Harga motor motocross terbaru","Daftar mobil listrik terbaru"]:
   self.assertIsNone(classify(title),title)
 def test_merge(self):
  now=datetime.now(timezone.utc)
  row=dict(title="Jadwal MotoGP",url="https://example.com/a",source="QA",category="Road Race",date=now.isoformat(),date_kind="published")
  items=merge([row,dict(row,url="https://example.com/b"),dict(row,title="Jadwal Drag Bike",url="javascript:alert(1)"),dict(row,title="Hasil Road Race",date=(now-timedelta(days=30)).isoformat()),dict(row,title="Promo Motor Listrik")],now)
  self.assertEqual(len(items),1)
  self.assertEqual(items[0]["category"],"MotoGP")
 def test_invalid_records(self):
  now=datetime.now(timezone.utc)
  row=dict(title="Jadwal MotoGP",url="https://example.com/a",source="QA",date=now.isoformat(),date_kind="published")
  bad=[None,{},dict(row,date_kind=None),dict(row,title=42),dict(row,source=" "),dict(row,date="2026-12-13T12:00:00"),dict(row,url="https://user:pass@example.com/a"),dict(row,date=(now+timedelta(days=1)).isoformat())]
  self.assertEqual(len(merge(bad+[row],now)),1)
if __name__=="__main__":unittest.main()
