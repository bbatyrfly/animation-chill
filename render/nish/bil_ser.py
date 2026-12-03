"""Финальная фраза «Это серия …» для роликов курса БИЛ (главы 3–9)."""
from nish_series import SERIES


def ser(key, last=False):
    """{series}-фраза для ru и kz: перечень роликов серии."""
    ru, kz = SERIES[key]["ru"], SERIES[key]["kz"]
    lst_ru = ", ".join(v[0].lower() + v[1:] for v in ru["videos"])
    lst_kz = ", ".join(v[0].lower() + v[1:] for v in kz["videos"])
    n_ru = ru["name"].split(": ", 1)[1]
    n_kz = kz["name"].split(": ", 1)[1]
    return ("{series}Это " + ("была " if last else "") + f"серия «{n_ru}»: {lst_ru}. ",
            "{series}Бұл — " + f"«{n_kz}» сериясы: {lst_kz}. ")
