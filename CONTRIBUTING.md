# Workflow na Githubie
Zaczynamy od tego, że na **Trello** przypisujemy sobie task i przenosimy go do zakładki **"W trakcie"**.
Następnie w zakładkach **Issues** dodajemy nowe Issue o nazwie taska na Trello, a w **Description** wpisujemy link do tego taska. 

Ważne! Po prawej jest zakładka *Assignees*, tam jest przycisk **Assign Yourself** - klikamy go i dajemy Create. Wtedy zostanie mu wygenerowany **numer z hashtagiem** - zapamiętujemy go na sekundkę.

### Branch
Przechodzimy do głównego okna z kodem, szukamy zakładki **branch** (znajduje się zaraz pod nazwą repozytorium). Klikamy przycisk **New branch** i nazywamy go:

**issue-{nr_issue który zapamiętaliśmy}** - przykład: issue-4

### Praca w Visualu
Gdy zalogujemy się do Githuba w Visualu, będziemy mogli wybrać branch na którym pracujemy. **Bardzo ważne jest, żeby pracować na swoim**. Często sprawdzajcie na którym teraz jesteście, bo tutaj można sporo namieszać.

Branche można zmieniać przyciskiem w lewym dolnym rogu: domyślnie **main**. Tam szukacie swojego brancha, który przed chwilą stworzyliście. Jeżeli go nie ma, w terminalu wpiszcie `git pull` - wtedy pobierze wam wszytskie zmiany.

## Commitowanie

Każdy commit musi zaczynać się od jednego z poniższych słów kluczowych:

**feat:** - kiedy dodajemy nową funkcjonalność

**refactor:** - kiedy poprawiamy już istniejącą funkcjonalność

**fix:** - kiedy coś naprawiamy

Następnie dajemy **#nr_issue**, czyli numer brancha, na którym jesteśmy (czyli numer issue, którym się zajmujemy). Na samym końcu dajemy opis zmian, które wprowadziliśmy. Przykład:

`feat: #42 added new API method`

`refactor: #2 changed main view`

`fix: #42 adding paper is now working properly`

Opisy nie muszą być długie, wręcz przeciwnie -**muszą być krótkie i konkretne**.

## Pull requesty

Kiedy skończycie pracę nad jakimś Issue, pierwsze co robicie to testujecie to jak najlepiej się da - nie chcemy robić czegoś powierzchownie i poprawiać to kilka razy (przechodziłem przez to - nie jest to przyjemne a zajmuje kupę czasu - więcej niż poprawienie od razu)

Kiedy upewnicie się że wszystko działa, wchodzicie na stronę Githuba (najłatwiej) i wchodzicie w zakładkę **Pull requests**. Klikacie _New pull request_ i **UWAGA zaznaczacie base: dev <- compare: {Twój issue}**

Nie robimy pull requestów do maina - tam trafiają większe zmiany raz na jakiś czas.

W Description dajecie link do taska na Trello. Po prawej:

- w Assignees dajecie siebie
- w Reviewers dajecie mnie (Quostek12)

Akceptujecie i czekacie, aż ocenimy ten kod. Dopiero wtedy mergujemy do **deva**
