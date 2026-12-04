# Модель данных

## Сущности

### Direction (направление подготовки)

| Поле | Тип | Описание |
|---|---|---|
| code | string | код направления, например 09.03.03 |
| title | string | наименование |
| profile | string | профиль подготовки |
| exams | list[string] | обязательные предметы ЕГЭ |
| passing_score | int | проходной балл прошлого года |
| budget_places | int | количество бюджетных мест |
| forms | list[string] | формы обучения |
| interests | list[string] | тематические интересы |

### ApplicantProfile (профиль абитуриента)

| Поле | Тип | Описание |
|---|---|---|
| scores | dict[string, int] | баллы по предметам |
| interests | list[string] | интересы |
| preferred_form | string | желаемая форма обучения |
| wants_budget | bool | нуждается в бюджетном месте |

## Хранение

Справочники — `data/directions.json`, `data/weights.json`, `data/profile_demo.json`.
Журнал расчётов — `reports/journal.jsonl`, по строке на расчёт.
