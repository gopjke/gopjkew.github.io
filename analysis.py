# Данные вакансий: (зарплата, отпуск, время_поездки)
jobs = [
   (37000, 25, 50),  # 1
   (50000, 30, 15),  # 2
   (25000, 20, 25),  # 3
   (27000, 30, 25),  # 4
   (37000, 20, 50),  # 5
   (46000, 20, 60),  # 6
   (39000, 15, 45),  # 7
   (44000, 30, 40),  # 8
   (33000, 25, 20),  # 9
   (35000, 15, 60),  #10
   (40000, 15, 55),  #11
   (36000, 20, 10),  #12
   (48000, 15, 55),  #13
   (47000, 30, 35),  #14
   (37000, 25, 10),  #15
   (44000, 15, 55),  #16
]

# Вспомогательные функции для доминирования по Парето (максимизация для зарплаты и отпуска, минимизация для времени)
def dominates(a, b):
   sa, va, ta = a
   sb, vb, tb = b
   # a доминирует b, если не хуже по всем и строго лучше хотя бы по одному
   return ((sa >= sb and va >= vb and ta <= tb) and (sa > sb or va > vb or ta < tb))

# Парето-оптимальные вакансии (индексация с единицы)
pareto = []
for i, a in enumerate(jobs):
   dominated = False
   for j, b in enumerate(jobs):
       if i != j and dominates(b, a):
           dominated = True
           break
   if not dominated:
       pareto.append(i + 1)
pareto_jobs = [jobs[i-1] for i in pareto]

# Нижние границы критериев: зарплата >=37k, отпуск >=25 дней. Оставим все варианты.
lb_salary = lambda x: x[0] >= 37_000
lb_vacation = lambda x: x[1] >= 25
lb_filtered_idx = [i+1 for i, v in enumerate(jobs) if lb_salary(v) and lb_vacation(v)]
lb_filtered = [jobs[i-1] for i in lb_filtered_idx]

# Субоптимизация: минимизируем время при зарплате >=44k и отпуске >=25 дней
sub_salary = lambda x: x[0] >= 44_000
sub_vacation = lambda x: x[1] >= 25
sub_candidates_idx = [i+1 for i, v in enumerate(jobs) if sub_salary(v) and sub_vacation(v)]
sub_candidates = [jobs[i-1] for i in sub_candidates_idx]
min_time = min(v[2] for v in sub_candidates)
sub_optimal_idx = [i+1 for i, v in enumerate(jobs) if sub_salary(v) and sub_vacation(v) and v[2] == min_time]
sub_optimal = [jobs[i-1] for i in sub_optimal_idx]

# Лексикографическая оптимизация: приоритет — зарплата (max), затем отпуск (max), затем время (min)
sorted_lex = sorted(
   [(i+1,) + v for i, v in enumerate(jobs)],
   key=lambda x: (-x[1], -x[2], x[3])
)
lex_best_idx = [sorted_lex[0][0]]
lex_best = [jobs[sorted_lex[0][0]-1]]

# Линейная свёртка: w_salary=6, w_vacation=3, w_time=-1 (нормализация не требуется для ранжирования)
w_s, w_v, w_t = 6, 3, -1
scores = [(i+1, v[0]*w_s + v[1]*w_v + v[2]*w_t) for i, v in enumerate(jobs)]
scores_sorted = sorted(scores, key=lambda x: x[1], reverse=True)
best_score_val = scores_sorted[0][1]
best_linear_idx = [i for i, s in scores_sorted if s == best_score_val]
best_linear = [jobs[i-1] for i in best_linear_idx]



print("Парето-оптимальные вакансии (номера):", pareto)
print("Парето-вакансии (зарплата, отпуск, время):", pareto_jobs)
print("Нижние границы критерии — прошедшие вакансии (номера):", lb_filtered_idx)
print("Нижние границы — вакансии:", lb_filtered)
print("Субоптимизация — кандидаты при зарплате>=44k и отпуске>=25 (номера):", sub_candidates_idx)
print("Субоптимизация — кандидаты:", sub_candidates)
print("Субоптимизация — оптимальные по времени (номера):", sub_optimal_idx)
print("Субоптимизация — оптимальные по времени:", sub_optimal)
print("Лексикографическая оптимизация — лучший вариант (номер):", lex_best_idx)
print("Лексикографическая оптимизация — лучший вариант:", lex_best)
print("Линейная свёртка — лучший балл:", best_score_val)
print("Линейная свёртка — лучшие вакансии (номера):", best_linear_idx)
print("Линейная свёртка — лучшие вакансии:", best_linear)



# Создание HTML-отчета с таблицей вакансий

# Список вакансий с номерами
job_numbers = list(range(1, len(jobs)+1))
all_data = zip(job_numbers, jobs)

# Формирование HTML-документа
html_report = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        table {{
            border-collapse: collapse;
            width: 100%;
        }}
        th, td {{
            padding: 8px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background-color: #f2f2f2;
        }}
    </style>
    <title>Анализ вакансий</title>
</head>
<body>
<h1>Таблица вакансий</h1>
<p><strong>Критерии:</strong></p>
<ul>
    <li>Зарплата (рубли)</li>
    <li>Длительность отпуска (дни)</li>
    <li>Время поездки на работу (минуты)</li>
</ul>

<table>
    <tr>
        <th>№ вакансии</th>
        <th>Зарплата</th>
        <th>Отпуск</th>
        <th>Время поездки</th>
    </tr>
    <!-- Таблица вакансий -->
    {''.join(f'<tr><td>{number}</td><td>{salary:,}</td><td>{vacation}</td><td>{travel}</td></tr>' for number, (salary, vacation, travel) in all_data)}
    
    <!-- Результирующие списки -->
    <tr><td colspan="4"><strong>Парето-вакансии:</strong> {', '.join(map(str, pareto))}</td></tr>
    <tr><td colspan="4"><strong>Прошедшие нижние границы:</strong> {', '.join(map(str, lb_filtered_idx))}</td></tr>
    <tr><td colspan="4"><strong>Субоптимизация (лучшая по времени среди зарплат≥44K и отпуска≥25):</strong> {', '.join(map(str, sub_optimal_idx))}</td></tr>
    <tr><td colspan="4"><strong>Лексикографическая оптимизация:</strong> {', '.join(map(str, lex_best_idx))}</td></tr>
    <tr><td colspan="4"><strong>Лучшая по линейной свёртке:</strong> {', '.join(map(str, best_linear_idx))}</td></tr>
  </table>
</body>
</html>
"""


# Сохранение отчета в файл report.html
with open('report.html', 'w', encoding='utf-8') as file:
    file.write(html_report)

print("Отчет сохранен в файл report.html")