"""ISPiK client-api wrapper. Uses JWT from the logged-in Chrome via CDP."""
import json
import requests
from cdp import get_token

BASE = "https://ispik.srce.hr/client-api"
POST_REAK = 60


class IspikAPI:
    def __init__(self, token=None, post_reak=POST_REAK):
        self.token = token or get_token()
        self.post_reak = post_reak
        self.s = requests.Session()
        self.s.headers.update({
            "Authorization": "Bearer " + self.token,
            "Accept": "application/json",
        })

    def _url(self, path):
        return BASE + path

    def get(self, path, **params):
        r = self.s.get(self._url(path), params=params, timeout=60)
        r.raise_for_status()
        return r.json()

    def post(self, path, body):
        r = self.s.post(self._url(path), json=body, timeout=120)
        r.raise_for_status()
        return r.json() if r.content else None

    def delete(self, path):
        r = self.s.delete(self._url(path), timeout=120)
        r.raise_for_status()
        return r.json() if r.content else None

    # --- endpoints ---
    def study_programs(self):
        return self.get(f"/reakreditacija/studijskiProgrami/{self.post_reak}",
                        jezik="hr", offset=0, limit=0)["data"]

    def tablica21(self, sifra_stud_prog):
        return self.get(f"/pokazatelji/tablica2_1/{self.post_reak}/{sifra_stud_prog}",
                        jezik="hr")

    def save_tablica21(self, sifra_stud_prog, payload):
        return self.post(f"/pokazatelji/tablica2_1/{self.post_reak}/{sifra_stud_prog}",
                         payload)

    def delete_tablica21(self, sifra_stud_prog):
        return self.delete(f"/pokazatelji/tablica2_1/{self.post_reak}/{sifra_stud_prog}")

    def ishodi_ucenja(self, sifra_stud_prog):
        return self.get(f"/reakreditacija/ishodiUcenja/{self.post_reak}/{sifra_stud_prog}")

    def predmeti(self, sifra_stud_prog=None):
        params = {}
        if sifra_stud_prog:
            params["sifraStudProg"] = sifra_stud_prog
        return self.get(f"/reakreditacija/predmeti/{self.post_reak}", **params)


if __name__ == "__main__":
    api = IspikAPI()
    progs = api.study_programs()
    print("study programs:", len(progs))
    t = api.tablica21(1993)
    print("tablica21 1993: predmeti", len(t["predmetIshodiDTOLista"]),
          "ishodi", len(t["ishodiDTOLista"]))
