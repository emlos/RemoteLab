# DONE:
0. projekt base, github \[Alicja\]
1. Basic Webserver \[Alicja\]
2. basic API \[Alicja\]
3. routowanie serwera \[Weronika\]
4. basic db connection (postegresql) \[Weronika\]
5. baza danych CRUD \[Weronika\]
6. obsługa zgody na kamerkę u użytkownika - rozpatrzenie również przypadku gdy użytkownik cofnie zgodę na udostępnianie jej \[Kinga\]
7. kalibracja - wyświetlanie 9 pkt \[Kinga\]
8. informacja czy twarz jest/nie jest widoczna \[Kinga\]
9. przerwanie testu w przypadku braku widocznej twarzy, gdy znów jest widoczna - kontynuacja testu \[Kinga\]
10. info o zakończonej kalibracji \[Kinga\]
11. detekcja oczu i źrenic na podglądzie przed kalibracją \[Marta\]
12. śledzenie kierunku spojrzenia z filtrowaniem mrugnięć i szumu \[Marta\]
13. wizualizacja spojrzenia w czasie rzeczywistym \[Marta\]
14. budowanie i walidacja modelu kalibracji oraz zapis danych do localstorage \[Marta\]
15. dodanie konfiguracji testu na podstawie jsona od gr 1 do schematu bazy \[Weronika]\
16. kontrolery POST/GET/DELETE do konfiguracji \[alicja\]
    

# TO DO
- separacje plikow serwowanych jako stronka (html/css/js) w osobne pliki, tzn globalny style.css, osobne html i skrypty js osobno od stronki - np do eyetrackingu, do rozpoznawania emocji, do walidacji kodu badania etc
- backend: dodanie kolumny is_deleted (true/false) i deleted_on do tabeli experiment_config ORAZ aktualizacja kontrolera DELETE konfiguracji eksperymentu żebu ustawiał tą flage podczas usuwania, zamiast usuwania bezpośrednio z bazy
- backend: tabela do kodow uczestnika `participation_codes`, kolumny -> code, study_id (foreign key), valid
- backend: dodanie generowanie kodow przez badacza (POST /api/v1/studies/{studyId}/codes {count: n}) i zapis kodow przypisanych do badania do bazy. 404 jak studyId nie istnieje w konfigach, 422 dla blednej ilosci, np {count: -1} albo {} (brak count)
- backend: zwracanie konfigu dla danego kodu GET /api/v1/participation/{code}/config - 404 jak kod nie istnieje, 410 jesli kod jest zuzyty
- backend: GET /api/v1/studies/{studyId}/codes - zwraca wszystkie niezużyte kody dla danego badania
- backend: POST /api/v1/participation/{code}/complete - ustawia kod na 'zużyty' w bazie danych

- frontend: dodanie htmla dla stronki 404, i podpiecie jej do routingu w pythonie 
- frontend: walidacja kodu uzytkownika (mozecie uzyc istniejacego GET /api/v1/participation/{code}/config -> zwraca konfiguracje jesli kod istnieje, zwraca 404 jesli kod nie istnieje i 410 jesli kod jest zuzyty)
- frontend: dwie mozliwosci rozpoczecia badania: 1. poprzez wpisanie kodu na stronce (to juz mamy) i 2. poprzez wywolanie naszej stronki z parametrem /?code=ABC... -> wyswietlanie stronki 404 jesli kod nie jest dozwolony, tzn walidujemy tak czy siak
- frontend: obsluga roznych typow badan z konfigu [w research.json są steps -> type: `website` `solid_color_screen`] - po skonczeniu kalibracji ma sie otwierac typ pierwszego kroku (`steps`) z konfiguracji - albo strona z url z konfiga w elemencie IFrame (<-wazne) albo solidny podany kolor
- frontend: ograniczenie/oldiczanie czasu badania, zgodnie z konfiguracja (`maxSessionDurationSec`) -> po czasie badanie ejst zakonczone i kod uczestnika musi byc ustawiony na zuzyty: POST /api/v1/participation/{code}/complete. badanie ejst rowniez zakonsczone kiedy uzytkownik zamknie stone z badaniem

- backend: dodaj tabele do zapisu danych z kalibracji -> calibration_data z kolumnami: code (foreign key), studyId (foreign key z configu), saved_at, type,samples (jsonb, z denych zebranych z frontendu (patrz niżej), is_deleted (true/false), deleted_on (datetime usuwania))
- backend: POST /api/v1/calibration/{code} -> zapis do bazy danych wynikow do tabeli calibration_data
- backend: GET /api/v1/calibration/{code} -> zwraca dane zapisane w tabeli calibration_data dla danego kodu
- backend: DELETE /api/v1/calibration/{code} -> ustawia flage is_deleted na true, i datetime current time
- frontend: usun zapisywanie do localstorage całkowicie
- frontend [może być dużo roboty z tym]: zbieranie danych OBU kabracji i ich zapis do jednego objektu js -> celujemy w 15Hz czestotliwosci probkowania, tzn 15 osobnych odczytow punktow oczu/emocji na sekunde. np w objekcie. zwracajcie wsyztskie SUROWE dane ktore sa wam dostepne, w formie:
    ```jsonc
        {
        "schemaVersion": 1,
        "studyId": "study-x", //id badania z konfigu
        "participantCode": "123", //kod badania od uzytkownika

        "samples": [ //dane zebrane podczas kalibracji, jeden objekt to jeden pomiar
            {
                "tMs": 1200, // dane pobrane w tej milisekundzie
                "phase": "eye_calibration", // ktora faza kalibracji jest wykonywana
                "target": { "xPct": 50, "yPct": 50 }, // gdzie byla kropka cel do patrzenia sie

                "raw": { //surowe dane z mediapipe
                    "landmarks": [], // MediaPipe face landmarks
                    "blendshapes": [], // MediaPipe blendshape scores
                    "headMatrix": [] // MediaPipe facial transformation matrix
                },

                "derived": {
                    "eyeFeatures": { "x": 0.12, "y": -0.03 }, //cechy oczu wyliczone z danych MediaPipe, wektor kierunku; to co podajemy do modelu kalibracji

                    "gaze": { "xPct": 48, "yPct": 52 }, //przewidywany punkt patrzenia na ekranie, wyliczony z eyeFeatures przez model kalibracji x i y w procentach obszaru
                    "valid": true // czy uznajemy to za znaleziona twarz
                }
            },
            ...
            {
                "tMs": 28000,
                "phase": "expression_calibration",
                "prompt": "smile", //o jaki wyraz twarzy proslilismy uzytkownika

                "raw": {
                    "landmarks": [], // MediaPipe
                    "blendshapes": [], // MediaPipe
                    "headMatrix": [] // MediaPipe
                },

                "derived": {
                    "valid": true //czy uznajemy to za wykonanie wyrazu twarzy z prompta
                }
            }
        ],
     }
    ```
    tu jest wazne zeby rejestrowac ROWNIEZ momenty w ktorych twarz nie zostala znaleziona. powiedzmy ze jesli przez 5s nie mozna znalezc twarzy, nie sa dodawane nowe probki do listy `samples`. jesli model wykrywania twarzy nie znalazl twarzy, albo oczu, albo wyrazy twarzy zapisujemy te dane ktore mozemy a pola nierozpoznane zostawiamy jako `null`
- frontend: wykrywanie/blokowanie przegladarek nie obslugujacych face api, np. starych werski explorera. wtedy musi byc pokazany komunikat o uzyciu nowszej przegladarki
- backend: podczas usuwania konfiga (DELETE /api/v1/config?studyId=…) wszystkie kody musza ustawione na zużyte -> wszystkie dane z kalibracji ustawione na is_deleted: true
- backend: żadne dane które posiadają kolumne is_deleted: true NIE mogą być zwracane przez żaden endpoint



<hr>

- backend (na później): po 30 dniach od zapisu wyniki konfiguracji/kalibracji/eksperymentu są usuwane (nie z flagą is_deleted, ale całkowicie)