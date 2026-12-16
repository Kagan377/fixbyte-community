"""Presentation and workflow rules for the existing stored status keys."""
DELIVERED = "Teslim edildi"
READY = "Teslime hazır"
CLOSED = {"Onarılamadı", "İptal edildi"}

LABELS = {
    "Teslim alındı": "Cihaz kabul edildi",
    "Araç teslim alındı": "Araç kabul edildi",
    "Ürün teslim alındı": "Ürün kabul edildi",
    "İnceleniyor": "Arıza tespiti yapılıyor",
    "Arıza tespiti": "Arıza tespiti yapılıyor",
    "Arıza tespit edildi": "Arıza tespit edildi",
    "Müşteri onayı bekleniyor": "Onay bekleniyor",
    "Onarım devam ediyor": "Onarım yapılıyor",
    "Servis işlemi devam ediyor": "Servis işlemi yapılıyor",
    "İşlem devam ediyor": "İşlem yapılıyor",
    "Dikim devam ediyor": "Dikim yapılıyor",
    "Yıkama devam ediyor": "Yıkama yapılıyor",
    DELIVERED: "Müşteriye teslim edildi",
}


def status_label(name: str | None):
    return LABELS.get(name, name)


def status_group(order):
    status = order.get("status", "")
    if order.get("delivered"):
        return "done"
    if status in CLOSED:
        return "closed"
    if status == READY:
        return "ready"
    if any(part in status.replace("İ", "i").lower() for part in ("onay", "bekle")):
        return "waiting"
    return "active"


def progress(order, statuses):
    if order.get("delivered"):
        return 100
    if order.get("status") in CLOSED:
        return None
    if order.get("status") == READY:
        return 90
    active = [item["name"] for item in sorted(statuses, key=lambda item: item.get("order", 0))
              if item["name"] not in CLOSED | {DELIVERED}]
    if order.get("status") not in active:
        return None
    last = active.index(READY) if READY in active else len(active)
    return min(89, round(active.index(order["status"]) * 90 / max(last, 1)))


def transitions(order, statuses):
    if order.get("delivered"):
        return []
    return [item["name"] for item in sorted(statuses, key=lambda item: item.get("order", 0))
            if item["name"] not in (order["status"], DELIVERED)]


def decorate(order, statuses):
    return {**order, "status_label": status_label(order.get("status")), "status_group": status_group(order),
            "progress": progress(order, statuses), "status_version": order.get("status_version", 0)}
