import zmq


def menu_yazdir():
    print("\n=== Basit Kütüphane İstemcisi ===")
    print("1 - Kitap ekle")
    print("2 - Kitap ara")
    print("3 - Kitap ödünç al")
    print("4 - Tüm kitapları listele")
    print("5 - Kitap iade et")
    print("0 - Çıkış")


def main():
    context = zmq.Context()
    socket = context.socket(zmq.REQ)
    socket.connect("tcp://localhost:1111")

    while True:
        menu_yazdir()
        secim = input("Seçimin: ").strip()

        if secim == "0":
            print("Çıkılıyor...")
            break

        elif secim == "1":
            baslik = input("Kitap adı: ")
            yazar = input("Yazar adı (boş bırakabilirsin): ")
            istek = {
                "action": "ekle",
                "title": baslik,
                "author": yazar
            }
            socket.send_json(istek)
            cevap = socket.recv_json()
            print("Sunucu cevabı:", cevap)

        elif secim == "2":
            kelime = input("Aranacak kelime: ")
            istek = {
                "action": "ara",
                "keyword": kelime
            }
            socket.send_json(istek)
            cevap = socket.recv_json()
            print("Sunucu cevabı:", cevap)

            if cevap.get("status") == "ok":
                for b in cevap.get("books", []):
                    durum = "Boşta" if b.get("available") else "Ödünç Alınmış"
                    print(f"- ID: {b['id']} | {b['title']} ({durum})")

        elif secim == "3":
            try:
                kitap_id = int(input("Ödünç almak istediğin kitabın ID'si: "))
            except ValueError:
                print("Sayı girmen lazım.")
                continue

            istek = {
                "action": "odunc_al",
                "id": kitap_id
            }
            socket.send_json(istek)
            cevap = socket.recv_json()
            print("Sunucu cevabı:", cevap)

        elif secim == "4":
            istek = {"action": "listele"}
            socket.send_json(istek)
            cevap = socket.recv_json()

            if cevap.get("status") == "ok":
                for b in cevap.get("books", []):
                    durum = "Boşta" if b.get("available") else "Ödünç Alınmış"
                    print(f"- ID: {b['id']} | {b['title']} ({durum})")

        elif secim == "5":
            try:
                kitap_id = int(input("İade etmek istediğin kitabın ID'si: "))
            except ValueError:
                print("Sayı girmen lazım.")
                continue

            istek = {
                "action": "iade",
                "id": kitap_id
            }
            socket.send_json(istek)
            cevap = socket.recv_json()
            print("Sunucu cevabı:", cevap)

        else:
            print("Geçersiz seçim.")


if __name__ == "__main__":
    main()