#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Visualizer - визуализация результатов поиска в стиле NVERTI Tools
"""
import sys
import random
import hashlib
import base64
from pathlib import Path
from urllib.parse import urlparse
from datetime import datetime
import requests
from io import BytesIO

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

REPORT_DIR = Path("report")

COLOR_CODE = {
    "RESET": "\033[0m", "GREEN": "\033[32m", "YELLOW": "\033[93m", 
    "RED": "\033[31m", "CYAN": "\033[36m", "BOLD": "\033[01m"
}

def print_status(message):
    print(f'{COLOR_CODE["CYAN"]}[~] {message}{COLOR_CODE["RESET"]}')

def print_success(message):
    print(f'{COLOR_CODE["GREEN"]}[+] {message}{COLOR_CODE["RESET"]}')

def print_error(message):
    print(f'{COLOR_CODE["RED"]}[!] {message}{COLOR_CODE["RESET"]}')

def load_temp_data(username: str):
    """Загружает временные данные"""
    temp_file = REPORT_DIR / f".{username}_temp.dat"
    if not temp_file.exists():
        print_error(f"Файл данных не найден: {temp_file}")
        return None
    
    import pickle
    try:
        with temp_file.open("rb") as f:
            data = pickle.load(f)
        return data
    except Exception as e:
        print_error(f"Ошибка загрузки данных: {e}")
        return None

def calculate_statistics(results):
    """Рассчитывает статистику"""
    if not results:
        return {}
    
    total = len(results)
    high_confidence = sum(1 for r in results if r.get('score', 0) >= 0.8)
    medium_confidence = sum(1 for r in results if 0.5 <= r.get('score', 0) < 0.8)
    low_confidence = sum(1 for r in results if 0.3 <= r.get('score', 0) < 0.5)
    no_match = sum(1 for r in results if r.get('score', 0) < 0.3)
    
    avatars_count = sum(1 for r in results if r.get('avatar'))
    avg_score = sum(r.get('score', 0) for r in results) / total if total > 0 else 0
    
    return {
        'total': total,
        'high_confidence': high_confidence,
        'medium_confidence': medium_confidence,
        'low_confidence': low_confidence,
        'no_match': no_match,
        'avg_score': avg_score,
        'found_count': high_confidence + medium_confidence,
        'avatars_count': avatars_count,
        'sorted_results': sorted(results, key=lambda x: x.get('score', 0), reverse=True)
    }

def get_confidence_color(score: float) -> str:
    if score >= 0.8:
        return "#10B981"  # зеленый
    elif score >= 0.5:
        return "#F59E0B"  # желтый
    elif score >= 0.3:
        return "#EF4444"  # красный
    else:
        return "#6B7280"  # серый

def get_confidence_label(score: float) -> str:
    if score >= 0.8:
        return "Высокая уверенность"
    elif score >= 0.5:
        return "Средняя уверенность"
    elif score >= 0.3:
        return "Низкая уверенность"
    else:
        return "Не найдено"

def download_image(url: str):
    """Скачивает изображение"""
    try:
        response = requests.get(url, timeout=10, 
                              headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})
        if response.status_code == 200:
            return response.content
    except:
        pass
    return None

def create_avatar_thumbnail(image_data: bytes, size: int = 80):
    """Создает миниатюру"""
    if not PIL_AVAILABLE:
        return None
    try:
        image = Image.open(BytesIO(image_data))
        image.thumbnail((size, size))
        buffered = BytesIO()
        image.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode()
        return f"data:image/png;base64,{img_str}"
    except:
        return None

def generate_enhanced_report(username: str, results, out_path: Path):
    """Генерирует улучшенный отчет"""
    if not results:
        html_content = """
        <!DOCTYPE html>
        <html lang="ru">
        <head>
            <meta charset="UTF-8">
            <title>Username Intelligence - No Results</title>
            <style>
                body { font-family: Arial, sans-serif; text-align: center; padding: 50px; }
                .container { max-width: 600px; margin: 0 auto; }
                .error { color: #dc2626; font-size: 18px; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🔍 Username Intelligence Report</h1>
                <div class="error">Нет данных для отображения</div>
                <p>Для пользователя: <strong>""" + username + """</strong></p>
            </div>
        </body>
        </html>
        """
        out_path.write_text(html_content, encoding="utf-8")
        return out_path
    
    stats = calculate_statistics(results)
    high_medium_results = [r for r in stats['sorted_results'] if r.get('score', 0) >= 0.3]
    top_results = high_medium_results[:25]  # Показываем топ 25 результатов
    
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    accent_color = "#dc2626"  # Красный цвет как в NVERTI
    
    # Генерация HTML контента
    service_items = []
    for i, result in enumerate(top_results):
        score = result.get('score', 0)
        avatar_url = result.get('avatar')
        
        avatar_thumbnail = None
        has_avatar = False
        if avatar_url:
            avatar_data = download_image(avatar_url)
            if avatar_data:
                avatar_thumbnail = create_avatar_thumbnail(avatar_data)
                has_avatar = True
        
        status_text = "✓ Найден" if score >= 0.5 else "? Возможно" if score >= 0.3 else "✗ Не найден"
        status_color = "#10B981" if score >= 0.5 else "#F59E0B" if score >= 0.3 else "#EF4444"
        
        service_item = f"""
        <div class="service-item">
            <div class="service-number">{i + 1}</div>
            <div class="service-avatar">
                {f'<img src="{avatar_thumbnail or avatar_url}" alt="Аватар" onerror="this.style.display=\\'none\\'; this.nextElementSibling.style.display=\\'block\\';">' if avatar_url else ''}
                <div class="no-avatar" style="{'display: none;' if avatar_url else 'display: block;'}">👤</div>
            </div>
            <div class="service-info">
                <div class="service-name">{result.get('site', 'Unknown')}</div>
                <div class="service-url">
                    <a href="{result.get('url', '#')}" target="_blank" rel="noopener">{result.get('url', '')[:70]}{'...' if len(result.get('url', '')) > 70 else ''}</a>
                </div>
                <div class="service-meta">
                    <span class="status-badge" style="background-color: {status_color};">
                        {status_text}
                    </span>
                    <span class="confidence-badge" style="background-color: {get_confidence_color(score)};">
                        {get_confidence_label(score)}
                    </span>
                    <span class="score">{int(score * 100)}%</span>
                    {f'<span class="avatar-badge">📷 Аватар</span>' if has_avatar else ''}
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: {score * 100}%; background-color: {get_confidence_color(score)};"></div>
                </div>
            </div>
        </div>
        """
        service_items.append(service_item)
    
    html_content = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Username Intelligence - {username}</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ 
            font-family: 'Inter', Arial, sans-serif; 
            background: linear-gradient(135deg, {accent_color}20, #00000010);
            padding: 20px;
            color: #1f2937;
        }}
        .container {{ 
            max-width: 1000px; 
            margin: 0 auto; 
            background: white; 
            border-radius: 12px; 
            padding: 30px;
            box-shadow: 0 10px 25px rgba(0,0,0,0.1);
            border: 1px solid #e5e7eb;
        }}
        .header {{ 
            text-align: center; 
            margin-bottom: 30px;
            padding-bottom: 20px;
            border-bottom: 2px solid #f3f4f6;
        }}
        .header h1 {{ 
            color: {accent_color}; 
            margin-bottom: 10px;
            font-size: 28px;
            font-weight: 700;
        }}
        .header p {{ 
            color: #6b7280;
            font-size: 16px;
        }}
        .stats {{ 
            display: grid; 
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); 
            gap: 15px; 
            margin-bottom: 30px; 
        }}
        .stat-card {{ 
            background: #f8fafc; 
            padding: 20px; 
            border-radius: 10px; 
            text-align: center;
            border: 1px solid #e2e8f0;
            transition: transform 0.2s ease;
        }}
        .stat-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }}
        .stat-number {{ 
            font-size: 32px; 
            font-weight: bold; 
            color: {accent_color};
            margin-bottom: 5px;
        }}
        .stat-label {{
            color: #64748b;
            font-size: 14px;
            font-weight: 500;
        }}
        .service-chain {{ 
            display: flex; 
            flex-direction: column; 
            gap: 12px; 
        }}
        .service-item {{ 
            display: flex; 
            align-items: center; 
            padding: 18px; 
            border: 1px solid #e5e7eb; 
            border-radius: 10px; 
            gap: 15px;
            background: white;
            transition: all 0.2s ease;
        }}
        .service-item:hover {{
            border-color: {accent_color}40;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        .service-number {{ 
            width: 36px; 
            height: 36px; 
            background: {accent_color}; 
            color: white; 
            border-radius: 50%; 
            display: flex; 
            align-items: center; 
            justify-content: center; 
            font-weight: bold;
            font-size: 14px;
            flex-shrink: 0;
        }}
        .service-avatar {{ 
            width: 50px; 
            height: 50px; 
            border-radius: 8px; 
            overflow: hidden;
            border: 2px solid #f1f5f9;
            flex-shrink: 0;
        }}
        .service-avatar img {{ 
            width: 100%; 
            height: 100%; 
            object-fit: cover; 
        }}
        .no-avatar {{ 
            width: 100%; 
            height: 100%; 
            background: #f8fafc; 
            display: flex; 
            align-items: center; 
            justify-content: center; 
            color: #9ca3af;
            font-size: 18px;
        }}
        .service-info {{ 
            flex: 1; 
        }}
        .service-name {{ 
            font-weight: 600; 
            margin-bottom: 6px;
            color: #1f2937;
            font-size: 16px;
        }}
        .service-url {{ 
            color: #6b7280; 
            font-size: 14px; 
            margin-bottom: 10px;
            word-break: break-all;
        }}
        .service-url a {{
            color: #3b82f6;
            text-decoration: none;
        }}
        .service-url a:hover {{
            text-decoration: underline;
        }}
        .service-meta {{ 
            display: flex; 
            gap: 8px; 
            align-items: center; 
            margin-bottom: 8px;
            flex-wrap: wrap;
        }}
        .status-badge, .confidence-badge {{ 
            padding: 4px 10px; 
            border-radius: 12px; 
            color: white; 
            font-size: 11px;
            font-weight: 500;
        }}
        .avatar-badge {{
            padding: 4px 8px;
            border-radius: 8px;
            background: #8b5cf6;
            color: white;
            font-size: 11px;
            font-weight: 500;
        }}
        .score {{ 
            font-weight: bold; 
            color: {accent_color};
            font-size: 14px;
        }}
        .progress-bar {{ 
            width: 100%; 
            height: 6px; 
            background: #f1f5f9; 
            border-radius: 3px; 
            overflow: hidden; 
        }}
        .progress-fill {{ 
            height: 100%; 
            transition: width 0.3s ease; 
        }}
        .footer {{ 
            text-align: center; 
            margin-top: 30px; 
            color: #6b7280; 
            font-size: 14px;
            padding-top: 20px;
            border-top: 1px solid #f3f4f6;
        }}
        @media (max-width: 768px) {{
            .container {{ padding: 20px; }}
            .service-item {{ flex-direction: column; align-items: flex-start; }}
            .service-meta {{ flex-direction: column; align-items: flex-start; }}
            .stats {{ grid-template-columns: 1fr 1fr; }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔍 Username Intelligence Report</h1>
            <p>Отчет для: <strong style="color: {accent_color}">{username}</strong> | Сгенерирован: {now}</p>
        </div>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-number">{stats['total']}</div>
                <div class="stat-label">Всего проверено</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{stats['found_count']}</div>
                <div class="stat-label">Найдено профилей</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{stats['avatars_count']}</div>
                <div class="stat-label">Аватарок</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{int(stats['avg_score'] * 100)}%</div>
                <div class="stat-label">Средний score</div>
            </div>
        </div>
        
        <div class="service-chain">
            {''.join(service_items) if service_items else '<div style="text-align: center; padding: 40px; color: #6b7280;">Нет результатов для отображения</div>'}
        </div>
        
        <div class="footer">
            <p>NVERTI Tools - Username Intelligence | {now}</p>
        </div>
    </div>
</body>
</html>"""
    
    out_path.write_text(html_content, encoding="utf-8")
    return out_path

def run_visualization(username: str):
    """Основная функция визуализации"""
    username = username.strip()
    
    print_status(f"Загрузка данных для: {username}")
    
    if not PIL_AVAILABLE:
        print_status("PIL не установлен. Установите: pip install Pillow")
    
    data = load_temp_data(username)
    if not data:
        print_error("Не удалось загрузить данные для визуализации")
        return None
    
    results = data.get("results", [])
    
    if not results:
        print_error("Нет данных для визуализации")
        return None
    
    print_success(f"Загружено результатов: {len(results)}")
    
    REPORT_DIR.mkdir(exist_ok=True)
    out_html = REPORT_DIR / f"{username}_report.html"
    
    print_status("Генерация HTML отчета...")
    generate_enhanced_report(username, results, out_html)
    
    # Очистка временного файла
    temp_file = REPORT_DIR / f".{username}_temp.dat"
    if temp_file.exists():
        temp_file.unlink()
    
    print_success(f"Отчет создан: {out_html}")
    return out_html

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Использование: python visualizer.py <username>")
        sys.exit(1)
    
    username = sys.argv[1]
    run_visualization(username)