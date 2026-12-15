# Knowledge check register

Контрольные вопросы ментора по проекту. Ответы заполняются на защите проекта
(после задачи 8). Статусы: answered / pending.

## Task 1
1. [answered] Зачем `get_settings()` обернут в `lru_cache`?
2. [answered] Зачем для паролей и ключей `SecretStr`, а не `str`?

## Task 2
3. [answered, confirm on defense] Почему `guest/guest` не работает с хоста через опубликованный порт 5672?
4. [answered, confirm on defense] Зачем `depends_on` с `condition: service_healthy`?

## Task 3
5. [pending defense] Почему `amount=1000` — это 10.00 USD?
6. [pending defense] Почему таймаут per-request из конфига, а не константа и не `sleep`?
7. [pending defense] Почему `extra="allow"`, а не `"forbid"`: выигрыш и потеря?

## Task 4
8. [pending defense] Зачем очистка таблицы и до, и после теста?
9. [pending defense] Почему `TRUNCATE ... RESTART IDENTITY`, а не `DELETE FROM payments`?
10. [pending defense] Почему `pg_connection` function-scoped, а `stripe_client` session-scoped?

## Task 5
11. [pending defense] Зачем Page Object Model и что в страницах хранить нельзя?
12. [pending defense] Почему локаторы по data-test, а не CSS-классы/XPath?
13. [pending defense] Почему browser session-scoped, а context/page function-scoped?
14. [pending defense] Почему клик в Playwright не гарантирует коммит навигации и где живет ожидание перехода?

## Task 6
15. [pending defense] Почему консьюмер обрабатывает heartbeat через process_data_events, а стаб не мог?
16. [pending defense] Почему ack отправляется после парсинга/валидации, а не до?
17. [pending defense] Почему негативный тест использует ограниченный timeout, а не sleep?
18. [pending defense] Почему thread_safe.Connection, а не BlockingConnection: IOLoop, heartbeat, потоки?
19. [pending defense] Почему неоднородный dict-литерал требует явной аннотации типа?
20. [pending defense] Чем deprecation отличается от breakage и почему мы подавили warning явно, а не мигрировали на API из docs latest?

## Task 7
21. [pending defense] Почему инфраструктура в CI поднимается через docker compose, а не через services-контейнеры GitHub Actions?
22. [pending defense] Зачем `if: always()` у Allure-шагов и teardown?
23. [pending defense] Зачем `concurrency` с `cancel-in-progress` и что он экономит?
