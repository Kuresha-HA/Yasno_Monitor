# Yasno Monitor for Home Assistant

![Yasno Monitor](assets/social_preview.png)

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Yasno Monitor** — надійна та швидка інтеграція графіків відключень електроенергії **Yasno** (Київ, Дніпро та область) через офіційне публічне JSON API (`app.yasno.ua`) **без HTML-парсингу вебсторінок, без капч та антиботів**.

---

## Чому Yasno Monitor?

| Проблема інших інтеграцій | Як вирішено в Yasno Monitor |
|---|---|
| `ha-yasno-outages` «ламається» і просить ручний Repair після кожної перенумерації `streetId` / `houseId` у Yasno | **Самолікування адреси (Self-Healing):** зберігаються текстові назви (`місто / вулиця / будинок`). При `404` або плановій перевірці інтеграція сама знаходить актуальні ID та групу |
| При перенесенні будинку в іншу групу (напр. `45.1 → 46.1`) створюються дублікати сенсорів `..._2`, ламаються автоматизації | **`unique_id` не містить номера групи** (`entry_id + key`). При зміні черги всі `entity_id` залишаються незмінними, а в HA прилітає подія `yasno_monitor_group_changed` + сповіщення |
| Парсери сайтів падають у `unavailable` кожні 20 хв через WAF/антибот | Чисте JSON API + **Anti-Flicker захист:** при тимчасовому мережевому збої зберігається останній валідний графік (статус з'єднання переходить у `degraded`/`error` без обнулення сенсорів) |
| Повільне оновлення (раз на 15 хв) та «хвіст» старого слоту після `XX:00` | Опитування API кожні **5 хв** (налаштовується `1..60` хв) + локальний посекундний таймер меж слотів та кожної хвилини |
| Розрізнені сенсори для автоматизацій | Готові сенсори: `minutes_to_outage`, `minutes_to_connectivity`, `schedule_today` / `schedule_tomorrow`, `total_outage_today` / `tomorrow`, `group`, 48 півгодинних слотів в атрибутах |

---

## Встановлення через HACS

1. Відкрийте **HACS → Integrations → ⋮ (меню) → Custom repositories**.
2. Вставте URL репозиторію: `https://github.com/Kuresha-HA/Yasno_Monitor`
3. Категорія: **Integration**.
4. Знайдіть **Yasno Monitor**, натисніть **Download** і перезапустіть Home Assistant.
5. Перейдіть до **Налаштування → Пристрої та служби → Додати інтеграцію → Yasno Monitor**.

---

## Налаштування (Config Flow / Options / Reconfigure)

- **Режим «За адресою» (рекомендовано):**
  Оберіть регіон → оператора (DSO) → місто (якщо регіон має населені пункти, наприклад Дніпро) → введіть фрагмент назви вулиці → оберіть вулицю → введіть номер будинку → оберіть точний будинок.
  Інтеграція запам'ятає текстову адресу й надалі сама відслідковуватиме перенумерацію ID та зміну черги.
- **Режим «За групою»:**
  Швидке додавання одразу по номеру черги (наприклад, `46.1`).
- **Параметри (Options):**
  - **Інтервал опитування графіка (`scan_interval`):** `1–60` хв (за замовчуванням `5` хв).
  - **Інтервал перевірки адреси (`address_check_interval`):** `1–24` год (за замовчуванням `1` год).
  - **Зберігати графік під час екстрених (`preserve_schedule_on_emergency`):** показувати останній плановий графік як орієнтир, поки діють екстрені відключення.
  - **Сповіщати про зміну групи (`notify_group_change`):** створювати Persistent Notification у HA при зміні черги будинку.

---

## Сутності (Entities)

### Сенсори (`sensor.*`)
| Ключ сутності | Опис | Приклад значення / особливостей |
|---|---|---|
| `electricity` | Поточний стан за графіком | `normal`, `outage`, `emergency`, `no_outages`, `unknown` |
| `group` | Поточна черга будинку (текст адреси та ID в атрибутах) | `46.1` |
| `next_planned_outage` | Найближче майбутнє планове відключення (`timestamp`) | `2026-12-01T19:00:00+02:00` |
| `next_connectivity` | Найближче повернення світла за графіком (`timestamp`, з урахуванням переходу через опівніч) | `2026-12-02T00:00:00+02:00` |
| `next_probable_outage` | Найближче можливе відключення («сіра зона», `timestamp`) | `unknown` або час слоту |
| `minutes_to_outage` | Хвилин до наступного планового відключення | `15` (або `unknown`) |
| `minutes_to_connectivity` | Хвилин до очікуваного включення | `150` (або `unknown`) |
| `status_today` | Статус графіка на сьогодні | `schedule_applies`, `no_outages`, `waiting_for_schedule`, `emergency_shutdowns`, `unknown` |
| `status_tomorrow` | Статус графіка на завтра | `waiting_for_schedule`, `schedule_applies`, ... |
| `schedule_today` | Читабельний розклад на сьогодні (атрибути: `slots`, `half_hours_48`, `total_outage_hours`) | `00:00–04:00, 09:00–15:00, 19:00–00:00` |
| `schedule_tomorrow` | Читабельний розклад на завтра | `Очікуємо графік` |
| `total_outage_today` | Скільки годин без світла сьогодні за графіком (`h`) | `15.0` |
| `total_outage_tomorrow` | Скільки годин без світла завтра за графіком (`h`) | `0.0` |
| `schedule_updated_on` | Час останнього оновлення графіка на сервері Yasno (`timestamp`) | `2026-12-01T18:30:01+00:00` |
| `connection` | Діагностика API Yasno (`diagnostic`) | `ok`, `degraded`, `error` |

### Бінарні сенсори (`binary_sensor.*`)
- **`power_scheduled`** (`device_class: power`): `on` — за графіком світло є (або не планується відключення), `off` — за графіком зараз відключення.
- **`emergency_outages`**: `on` — оголошено екстрені відключення (`EmergencyShutdowns`), `off` — ні.

### Календарі (`calendar.*`) та Кнопки (`button.*`)
- `calendar.*_planned_outages` — календар планових відключень (з об'єднанням суміжних слотів через 00:00).
- `calendar.*_probable_outages` — календар можливих тижневих відключень.
- `button.*_refresh_schedule` — примусово оновити графік зараз.
- `button.*_recheck_address` — примусово перевірити групу за адресою прямо зараз.

---

## Подія зміни групи (`yasno_monitor_group_changed`)

Коли Yasno/ДТЕК переносить вашу адресу в іншу чергу (наприклад, з `46.1` у `47.2`), інтеграція автоматично оновлює конфігурацію, зберігає стабільні `entity_id` і публікує подію `yasno_monitor_group_changed` із даними:
- `entry_id`, `title`, `address`, `old_group`, `new_group`

Приклад автоматизації сповіщення в Telegram при зміні групи:
```yaml
automation:
  - alias: "Yasno: Увага, змінилась черга будинку"
    trigger:
      - trigger: event
        event_type: yasno_monitor_group_changed
    action:
      - action: notify.telegram
        data:
          message: >-
            🔄 ДТЕК змінив чергу для {{ trigger.event.data.address }}:
            {{ trigger.event.data.old_group }} ➡️ {{ trigger.event.data.new_group }}
```
