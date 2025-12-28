import json
import os
import zmq

#DOSYA_ADI = input("kitap_listesi.json : ")
DOSYA_ADI = "kitap_listesi.json"

def veri_yukle():
    if not os.path.exists(DOSYA_ADI):
        data = {"books": []}
        veri_kaydet(data)
        return data

    with open(DOSYA_ADI, "r", encoding="utf-8") as f:
        return json.load(f)


def veri_kaydet(data):
    with open(DOSYA_ADI, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def istek_isle(istek):
    data = veri_yukle()
    eylem = istek.get("action")

    # 1) Kitap ekle
    if eylem == "ekle":
        baslik = istek.get("title", "")
        yazar = istek.get("author", "")

        if not baslik:
            return {"status": "error", "message": "Kitap adı boş olamaz"}

        if data["books"]:
            yeni_id = max(b["id"] for b in data["books"]) + 1
        else:
            yeni_id = 1

        kitap = {
            "id": yeni_id,
            "title": baslik,
            "author": yazar,
            "available": True
        }
        data["books"].append(kitap)
        veri_kaydet(data)

        return {
            "status": "ok",
            "message": f"Kitap eklendi. ID: {yeni_id}",
            "book": kitap
        }

    # 2) Kitap listele
    elif eylem == "listele":
        return {
            "status": "ok",
            "message": f"Toplam {len(data['books'])} kitap var.",
            "books": data["books"]
        }

    # 3) Kitap ara
    elif eylem == "ara":
        kelime = istek.get("keyword", "").lower()
        sonuc = []
        for b in data["books"]:
            if kelime in b["title"].lower():
                sonuc.append(b)

        return {
            "status": "ok",
            "message": f"{len(sonuc)} sonuç bulundu.",
            "books": sonuc
        }

    # 4) Ödünç al
    elif eylem == "odunc_al":
        kitap_id = istek.get("id")
        if kitap_id is None:
            return {"status": "error", "message": "id göndermen lazım."}

        bulundu = False
        for b in data["books"]:
            if b["id"] == kitap_id:
                bulundu = True
                if b["available"]:
                    b["available"] = False
                    veri_kaydet(data)
                    return {
                        "status": "ok",
                        "message": f"{b['title']} ödünç verildi.",
                        "book": b
                    }
                else:
                    return {
                        "status": "error",
                        "message": "Bu kitap zaten ödünç verilmiş."
                    }

        if not bulundu:
            return {"status": "error", "message": "Bu id'ye ait kitap yok."}

    # 5) İade et
    elif eylem == "iade":
        kitap_id = istek.get("id")
        if kitap_id is None:
            return {"status": "error", "message": "id göndermen lazım."}

        bulundu = False
        for b in data["books"]:
            if b["id"] == kitap_id:
                bulundu = True
                if not b["available"]:
                    b["available"] = True
                    veri_kaydet(data)
                    return {
                        "status": "ok",
                        "message": f"{b['title']} iade edildi.",
                        "book": b
                    }
                else:
                    return {
                        "status": "error",
                        "message": "Bu kitap ödünç alınmamış durumda."
                    }

        if not bulundu:
            return {"status": "error", "message": "Bu id'ye ait kitap yok."}

    else:
        return {"status": "error", "message": "Bilinmeyen işlem."}


def main():
    context = zmq.Context()
    socket = context.socket(zmq.REP)
    socket.bind("tcp://*:1111")  # 1111 portunu dinle

    print("Sunucu çalışıyor. İstek bekleniyor...")

    while True:
        istek = socket.recv_json()
        print("Gelen istek:", istek)

        cevap = istek_isle(istek)

        socket.send_json(cevap)


if __name__ == "__main__":
    main()