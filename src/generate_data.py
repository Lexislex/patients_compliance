"""
Скрипт для генерации расширенного набора данных по приверженности терапии
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Устанавливаем seed для воспроизводимости
random.seed(42)
np.random.seed(42)

# Справочник препаратов (не меняется)
DRUGS = [
    {'drug_id': 'DRG001', 'drug_name': 'Апиксабан', 'dosage_form': 'таблетка', 'strength': '5 мг', 'daily_dosage': 2, 'units_per_day': 2},
    {'drug_id': 'DRG002', 'drug_name': 'Ривароксабан', 'dosage_form': 'таблетка', 'strength': '20 мг', 'daily_dosage': 1, 'units_per_day': 1},
    {'drug_id': 'DRG003', 'drug_name': 'Дабигатран', 'dosage_form': 'капсула', 'strength': '150 мг', 'daily_dosage': 2, 'units_per_day': 2},
    {'drug_id': 'DRG004', 'drug_name': 'Варфарин', 'dosage_form': 'таблетка', 'strength': '2.5 мг', 'daily_dosage': 1, 'units_per_day': 1},
    {'drug_id': 'DRG005', 'drug_name': 'Бисопролол', 'dosage_form': 'таблетка', 'strength': '5 мг', 'daily_dosage': 1, 'units_per_day': 1},
    {'drug_id': 'DRG006', 'drug_name': 'Метопролол', 'dosage_form': 'таблетка', 'strength': '50 мг', 'daily_dosage': 2, 'units_per_day': 2},
    {'drug_id': 'DRG007', 'drug_name': 'Пропафенон', 'dosage_form': 'таблетка', 'strength': '150 мг', 'daily_dosage': 3, 'units_per_day': 3},
    {'drug_id': 'DRG008', 'drug_name': 'Амиодарон', 'dosage_form': 'таблетка', 'strength': '200 мг', 'daily_dosage': 1, 'units_per_day': 1},
]

# Профили приверженности
ADHERENCE_PROFILES = {
    'high': {  # Высокая приверженность (PDC > 80%)
        'dispensation_delay_days': (0, 3),  # задержка получения в днях
        'quantity_compliance': (0.95, 1.0),  # доля от назначенного количества
        'skip_probability': 0.05,  # вероятность пропуска получения
        'continuation_probability': 0.95,  # вероятность продолжения терапии
    },
    'medium': {  # Средняя приверженность (PDC 50-80%)
        'dispensation_delay_days': (0, 14),
        'quantity_compliance': (0.7, 1.0),
        'skip_probability': 0.25,
        'continuation_probability': 0.75,
    },
    'low': {  # Низкая приверженность (PDC < 50%)
        'dispensation_delay_days': (0, 30),
        'quantity_compliance': (0.4, 0.9),
        'skip_probability': 0.5,
        'continuation_probability': 0.5,
    }
}

def generate_patient_therapy(patient_id, start_date, adherence_profile, num_periods=6):
    """
    Генерирует данные о назначениях, рецептах и выдачах для одного пациента

    Args:
        patient_id: ID пациента
        start_date: дата начала терапии
        adherence_profile: профиль приверженности ('high', 'medium', 'low')
        num_periods: количество периодов назначений (по умолчанию 6 месяцев)
    """
    profile = ADHERENCE_PROFILES[adherence_profile]

    # Выбираем 1-2 препарата для пациента (антикоагулянт + опционально бета-блокатор)
    anticoagulants = [d for d in DRUGS if d['drug_id'] in ['DRG001', 'DRG002', 'DRG003', 'DRG004']]
    beta_blockers = [d for d in DRUGS if d['drug_id'] in ['DRG005', 'DRG006', 'DRG007', 'DRG008']]

    selected_drugs = [random.choice(anticoagulants)]
    if random.random() > 0.3:  # 70% пациентов получают и бета-блокатор
        selected_drugs.append(random.choice(beta_blockers))

    orders = []
    prescriptions = []
    dispensations = []

    order_counter = 0
    rx_counter = 0
    dsp_counter = 0

    # Создаем долгосрочные назначения (обычно 1-2 на весь период)
    for drug in selected_drugs:
        order_counter += 1
        order_id = f"ORD{patient_id[2:]}{order_counter:03d}"

        dose_mg = float(drug['strength'].split()[0])
        instructions_options = ['Принимать постоянно', 'Принимать утром', 'Принимать вечером', 'Принимать после еды']
        instructions = random.choice(instructions_options)

        # Создаем одно назначение на длительный период (например, 6 месяцев)
        order = {
            'order_id': order_id,
            'patient_id': patient_id,
            'drug_id': drug['drug_id'],
            'order_date': start_date.strftime('%Y-%m-%d'),
            'dose_mg': dose_mg,
            'frequency_per_day': drug['units_per_day'],
            'treatment_duration_days': 180,  # 6 месяцев
            'instructions': instructions
        }
        orders.append(order)

        # На основании одного назначения создаем несколько рецептов (ежемесячно)
        current_date = start_date

        for period in range(num_periods):
            # Проверяем, продолжает ли пациент терапию
            if period > 0 and random.random() > profile['continuation_probability']:
                break

            rx_counter += 1
            prescription_id = f"RX{patient_id[2:]}{rx_counter:03d}"

            # Длительность рецепта (обычно 30 дней)
            prescription_duration = 30
            quantity_units = prescription_duration * drug['units_per_day']

            # Создаем рецепт на основании назначения
            prescription = {
                'patient_id': patient_id,
                'prescription_id': prescription_id,
                'drug_id': drug['drug_id'],
                'prescription_date': current_date.strftime('%Y-%m-%d'),
                'quantity_prescribed': quantity_units,
                'dose_mg': dose_mg,
                'order_id': order_id  # Связь с назначением
            }
            prescriptions.append(prescription)

            # Создаем выдачи (с учетом профиля приверженности)
            if random.random() > profile['skip_probability']:
                dsp_counter += 1

                # Задержка в получении
                delay = random.randint(*profile['dispensation_delay_days'])
                dispensation_date = current_date + timedelta(days=delay)

                # Количество выданного препарата
                compliance_ratio = random.uniform(*profile['quantity_compliance'])
                quantity_dispensed = int(quantity_units * compliance_ratio)

                # Примечания
                if compliance_ratio >= 0.95:
                    notes = 'Получено полностью'
                elif compliance_ratio >= 0.7:
                    notes = 'Получено частично'
                else:
                    notes = 'Получено минимальное количество'

                dispensation = {
                    'dispensation_id': f"DSP{patient_id[2:]}{dsp_counter:03d}",
                    'patient_id': patient_id,
                    'prescription_id': prescription_id,
                    'drug_id': drug['drug_id'],
                    'dispensation_date': dispensation_date.strftime('%Y-%m-%d'),
                    'quantity_dispensed': quantity_dispensed,
                    'notes': notes
                }
                dispensations.append(dispensation)

            # Переходим к следующему периоду (обычно через месяц)
            current_date += timedelta(days=30)

    return orders, prescriptions, dispensations


def generate_full_dataset(num_patients=50, start_date='2023-01-01'):
    """
    Генерирует полный набор данных для всех пациентов
    """
    start_dt = datetime.strptime(start_date, '%Y-%m-%d')

    all_orders = []
    all_prescriptions = []
    all_dispensations = []

    # Распределяем пациентов по профилям приверженности
    # 30% - высокая, 50% - средняя, 20% - низкая
    adherence_distribution = (
        ['high'] * int(num_patients * 0.3) +
        ['medium'] * int(num_patients * 0.5) +
        ['low'] * int(num_patients * 0.2)
    )

    # Добавляем пациентов до нужного количества
    while len(adherence_distribution) < num_patients:
        adherence_distribution.append(random.choice(['high', 'medium', 'low']))

    random.shuffle(adherence_distribution)

    for i in range(num_patients):
        patient_id = f"PT{i+1:03d}"
        adherence_profile = adherence_distribution[i]

        # Варьируем дату начала терапии (в течение первых 3 месяцев)
        patient_start = start_dt + timedelta(days=random.randint(0, 90))

        orders, prescriptions, dispensations = generate_patient_therapy(
            patient_id, patient_start, adherence_profile
        )

        all_orders.extend(orders)
        all_prescriptions.extend(prescriptions)
        all_dispensations.extend(dispensations)

    # Создаем датафреймы
    df_orders = pd.DataFrame(all_orders)
    df_prescriptions = pd.DataFrame(all_prescriptions)
    df_dispensations = pd.DataFrame(all_dispensations)
    df_drugs = pd.DataFrame(DRUGS)

    return df_drugs, df_orders, df_prescriptions, df_dispensations


def save_datasets(output_dir='../data'):
    """
    Генерирует и сохраняет все датасеты
    """
    print("Генерация данных...")
    df_drugs, df_orders, df_prescriptions, df_dispensations = generate_full_dataset(num_patients=50)

    print(f"Сгенерировано:")
    print(f"  - Препаратов: {len(df_drugs)}")
    print(f"  - Пациентов: 50")
    print(f"  - Назначений: {len(df_orders)}")
    print(f"  - Рецептов: {len(df_prescriptions)}")
    print(f"  - Выдач: {len(df_dispensations)}")

    print(f"\nСохранение в {output_dir}...")
    df_drugs.to_csv(f'{output_dir}/drug_regimen.csv', sep=';', index=False)
    df_orders.to_csv(f'{output_dir}/prescription_orders.csv', sep=';', index=False)
    df_prescriptions.to_csv(f'{output_dir}/prescriptions.csv', sep=';', index=False)
    df_dispensations.to_csv(f'{output_dir}/dispensations.csv', sep=';', index=False)

    print("Готово!")

    # Выводим статистику по приверженности
    print("\n=== Статистика по приверженности ===")

    # Подсчет PDC для быстрой проверки
    # Сначала объединяем dispensations с prescriptions, затем с orders
    df_full = df_dispensations.merge(
        df_prescriptions[['prescription_id', 'order_id', 'patient_id']],
        on='prescription_id',
        how='left'
    ).merge(
        df_orders[['order_id', 'frequency_per_day']],
        on='order_id',
        how='left'
    )

    df_full['days_covered'] = df_full['quantity_dispensed'] / df_full['frequency_per_day']

    patient_stats = df_full.groupby('patient_id_x').agg({
        'days_covered': 'sum',
        'dispensation_id': 'count'
    }).reset_index()
    patient_stats.columns = ['patient_id', 'total_days_covered', 'num_dispensations']

    print(f"Среднее количество выдач на пациента: {patient_stats['num_dispensations'].mean():.1f}")
    print(f"Средняя длительность покрытия: {patient_stats['total_days_covered'].mean():.1f} дней")
    print(f"\nНазначений (orders): {len(df_orders)}")
    print(f"Рецептов (prescriptions): {len(df_prescriptions)}")
    print(f"Среднее рецептов на назначение: {len(df_prescriptions) / len(df_orders):.1f}")


if __name__ == '__main__':
    import os

    # Определяем путь к директории data относительно скрипта
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(script_dir, '..', 'data')

    save_datasets(data_dir)
