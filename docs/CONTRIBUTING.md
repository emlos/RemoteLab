# Praca zespołowa z GitHubem

>Każdy feature jest jednum takiem. galezie tworzymy przez githuba. Zmiany trafiają do `main` przez pull request (PR) po zatwierdzeniu przez co najmniej jedną inną osobe

## Rozpoczęcie zadania

<details>
    <summary>PowerShell (klinknij)</summary>
    &nbsp

```powershell
git checkout main
git pull origin main
.\.venv\Scripts\Activate.ps1
.\.venv\Scripts\python.exe -m alembic upgrade head
```
</details>
&nbsp
<details>
    <summary>macOS (kliknij)</summary>
    &nbsp

```bash
git checkout main
git pull origin main
source .venv/bin/activate
python3 -m alembic upgrade head
```
</details>

## Taski

### [wejdz na strone projektu](https://github.com/users/emlos/projects/6)

wybierz sobie taska. oznaczylam tagami ktore taski sa na front i backend

![alt text](./CONTRIBUTING-01.png)

1. dodaj siebie jako wykonawce
2. stwoz brancha na GITHUBIE

otworzy sie okienko:

![alt text](./CONTRIBUTING-02.png)

3. zostawiasz wszystko jak chcesz i klikasz dalej

otworzy sie kolejne okienko:

![alt text](./CONTRIBUTING-03.png)

4. kopijujesz komendy i wykonujesz je u siebie na branchu **main**

![alt text](./CONTRIBUTING-04.png)

5. przeciagasz taska do kolumny in progress

wtedy jestes gotowe - rob swoje zmiany jak idzie...

## Wysłanie zmian

**SPRAWDZ CZY DZIALA** a potem:

```powershell
git add .
git commit -m "opis twojej zmiany, nie rozpisuj sie"
git push
```

jak skommitujesz ostatnie zmiany, i wpushujesz na repo to po kolei:

![alt text](./CONTRIBUTING-05.png)

6. przeciagasz taska do kolumny done

na GH otwórz **Pull requests → New pull request**. Ustaw `base: main` i `compare: feature/krotki-opis`. Opisz zmianę i sposób sprawdzenia, a następnie poproś inną osobę z zespołu o review. Gdy PR ma zatwierdzenie i uwagi są rozwiązane, użyj **Squash and merge**

## jesli sa konflikty albo ktos zmergował PRa zanim ty to zrobiłas i github krzyczy ze "cannot merge branch ... main is ahead by n commits"

Zaktualizuj swoją gałąź zanim ktos inny zatwierdzi + zmergue twoj merge review.

```powershell
git fetch origin
git merge origin/main
```

>W razie konfliktu popraw wskazane pliki, zapisz je, wykonaj `git add .`, `git commit`, a potem ponownie `git push`. git push na koniec jest **bardzo** wazne

a w razie problemow to pykaj do mnie kochana ja ci zalatwie niebo i ziemie no i wsyztsko

#
podpisano, <br>
wasz #Admin
