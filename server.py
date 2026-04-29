import socket

HOST, PORT = '127.0.0.1', 9999
BUFFER_SIZE = 1024

clienti_conectati = {}
mesaje_stocate = []
id_counter = 1

server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server_socket.bind((HOST, PORT))

print(f"SERVER UDP pornit pe {HOST}:{PORT}")

while True:
    try:
        date_brute, adresa_client = server_socket.recvfrom(BUFFER_SIZE)
        mesaj_primit = date_brute.decode('utf-8').strip()
        parti = mesaj_primit.split(' ', 1)
        comanda = parti[0].upper()
        argumente = parti[1] if len(parti) > 1 else ''

        if comanda != 'CONNECT' and adresa_client not in clienti_conectati:
            raspuns = "EROARE: Trebuie sa te conectezi intai."
        elif comanda == 'CONNECT':
            if adresa_client in clienti_conectati:
                raspuns = "EROARE: Esti deja conectat."
            else:
                clienti_conectati[adresa_client] = True
                raspuns = f"OK: Conectat. Clienti activi: {len(clienti_conectati)}"
        elif comanda == 'PUBLISH':
            nou_mesaj = {"id": id_counter, "text": argumente, "autor": adresa_client}
            mesaje_stocate.append(nou_mesaj)
            raspuns = f"OK: Mesaj publicat cu ID={id_counter}"
            id_counter += 1
        elif comanda == 'LIST':
            if not mesaje_stocate: raspuns = "INFO: Nu sunt mesaje."
            else: raspuns = "Mesaje:\n" + "\n".join([f"[{m['id']}] {m['text']}" for m in mesaje_stocate])
        elif comanda == 'DELETE':
            try:
                id_del = int(argumente)
                m = next((x for x in mesaje_stocate if x["id"] == id_del), None)
                if m:
                    if m["autor"] == adresa_client:
                        mesaje_stocate.remove(m)
                        raspuns = f"OK: Sters mesajul {id_del}"
                    else: raspuns = "EROARE: Nu esti autorul!"
                else: raspuns = "EROARE: ID inexistent."
            except: raspuns = "EROARE: ID invalid."
        elif comanda == 'DISCONNECT':
            clienti_conectati.pop(adresa_client, None)
            raspuns = "OK: Deconectat."
        else: raspuns = "EROARE: Comanda necunoscuta."

        server_socket.sendto(raspuns.encode('utf-8'), adresa_client)
    except Exception as e: print(f"Eroare: {e}")