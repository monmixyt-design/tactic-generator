import os
import logging
import random
from flask import Flask, render_template, request, redirect, url_for, session

# --- БЛОК НАСТРОЙКИ ПУТЕЙ И ЛОГИРОВАНИЯ ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
server_log_path = '/home/c/ce091323/public_html/error_log.txt'
log_file = server_log_path if os.path.exists('/home/c/ce091323/public_html/') else 'error_log.txt'

logging.basicConfig(
    filename=log_file,
    level=logging.DEBUG,
    format='%(asctime)s %(levelname)s: %(message)s'
)
# ------------------------------------------

# Импортируем функцию подключения из твоего файла database.py (там должен быть psycopg2)
from database import get_db_connection

app = Flask(__name__)
app.secret_key = 'super_secret_key_avatar_123'

SCENARIOS = [
    {"id": 0, "title": "Уровень 1: Осада орков", "desc": "50 орков у ворот. У вас 10 лучников и ров.", "keywords": ["лучник", "ров", "стрел"], "hint": "Советник: 'Орков задержат глубокие ямы, а наши стрелки сделают остальное.'", "win": "Орки в ужасе бегут! Ваши лучники и глубокий ров стали для них непреодолимой преградой.", "loss": "Орки переплыли ров и выломали ворота. Замок пал под натиском орды."},
    {"id": 1, "title": "Уровень 2: Голодный дракон", "desc": "Дракон летит к складу зерна. Есть баллиста и цепи.", "keywords": ["баллист", "цепь", "спрятать"], "hint": "Советник: 'Чтобы сбить зверя, нужно тяжелое осадное орудие и оковы.'", "win": "Точный выстрел из баллисты пригвоздил чудовище к земле! Деревня спасена.", "loss": "Дракон сжег склад и закусил баллистой. Деревня обречена на голод."},
    {"id": 2, "title": "Уровень 3: Ночная диверсия", "desc": "Враг спит. У вас бочка пороха и 3 разведчика.", "keywords": ["тихо", "ночь", "взорвать", "порох"], "hint": "Советник: 'Главное — скрытность. Используйте взрывчатку, пока часовые дремлют.'", "win": "БУМ! Лагерь врага взлетел на воздух, пока они спали. Чистая работа разведки.", "loss": "Разведчик наступил на сухую ветку. Диверсантов поймали и допросили."},
    {"id": 3, "title": "Уровень 4: Черноводная (GOT)", "desc": "Флот Станниса Баратеона входит в гавань. У вас запасы дикого огня.", "keywords": ["дикий огонь", "зелен", "поджечь", "цепь"], "hint": "Советник: 'Зеленое пламя пожрет их корабли, если вы перекроете выход из залива.'", "win": "Небо окрасилось в зеленый! Весь флот сгорел в магическом пламени. Королевская Гавань спасена!", "loss": "Вы не успели поджечь фитиль. Станнис занял Железный Трон, а вы потеряли голову."},
    {"id": 4, "title": "Уровень 5: Засада в лесу", "desc": "Караван идет по тропе. У вас 20 пехотинцев в кустах.", "keywords": ["дерев", "засада", "окружить"], "hint": "Советник: 'Спрячьтесь за стволами и атакуйте со всех сторон разом.'", "win": "Караван окружен за считанные секунды. Теперь всё золото принадлежит вам!", "loss": "Охрана каравана оказалась сильнее. Ваши люди в панике отступили."},
    {"id": 5, "title": "Уровень 6: Защита колодца", "desc": "В пустыне враг хочет отравить ваш единственный колодец.", "keywords": ["вода", "забор", "охрана"], "hint": "Советник: 'Нужно крепкое ограждение и надежные люди на посту у воды.'", "win": "Вода чиста! Враг не смог пробиться сквозь вашу элитную стражу.", "loss": "Диверсанты прокрались к колодцу. Теперь всё ваше войско страдает от жажды."},
    {"id": 6, "title": "Уровень 7: Тайная комната (HP)", "desc": "Василиск ползет по трубам школы. У вас меч Гриффиндора и Фоукс.", "keywords": ["меч", "феникс", "глаз", "яд", "убить"], "hint": "Советник: 'Пусть птица лишит змея зрения, а вы используйте клинок основателя.'", "win": "Фоукс ослепил змея, а вы пронзили его пасть мечом Гриффиндора! 50 очков факультету!", "loss": "Вы застыли, встретившись взглядом с Василиском. Жаль, что Фоукс не успел."},
    {"id": 7, "title": "Уровень 8: Ледяное озеро", "desc": "Враг идет по льду озера. У вас горящие стрелы.", "keywords": ["лед", "огонь", "трещин"], "hint": "Советник: 'Лед хрупок. Жар стрел может превратить твердь в ледяную ловушку.'", "win": "Лед треснул! Тяжелая конница врага мгновенно ушла под воду. Озеро стало их могилой.", "loss": "Враг успел добежать до берега. Лед оказался достаточно крепким для их доспехов."},
    {"id": 8, "title": "Уровень 9: Мятеж в ратуше", "desc": "Горожане штурмуют ваш дом. У вас стража и мешки с золотом.", "keywords": ["золото", "подкуп", "успокоить"], "hint": "Советник: 'Мечи только разозлят толпу. Купите верность главарей мятежа.'", "win": "Золото творит чудеса. Лидеры бунта куплены, а толпа мирно разошлась по домам.", "loss": "Разъяренная толпа вынесла двери. Золото вам больше не понадобится."},
    {"id": 9, "title": "Уровень 10: Финал (Аватар)", "desc": "Хозяин Огня Озай хочет сжечь мир. Вы — Аватар Аанг.", "keywords": ["аанг", "энергия", "стихии", "состояние аватара", "магия"], "hint": "Советник: 'Пробудите мощь всех предков и лишите тирана его внутренней силы.'", "win": "Вы продемонстрировали небывалую мощь всех стихий, вошли в состояние Аватара и лишили узурпатора магии навсегда!", "loss": "Озай оказался сильнее. Мир погрузился во тьму и пламя еще на сто лет."}
]

@app.route('/')
def index():
    if 'user_id' not in session: return redirect(url_for('login_logic'))
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT COUNT(DISTINCT situation_text) FROM results WHERE user_id = %s AND score >= 60', (session['user_id'],))
    res = cur.fetchone()
    # В psycopg2 результат кортеж, берем первый элемент [0]
    completed_count = res[0] if res else 0
    cur.close()
    conn.close()
    unlocked_level = completed_count + 1
    return render_template('index.html', scenarios=SCENARIOS, unlocked=unlocked_level)

@app.route('/login', methods=['GET', 'POST'])
def login_logic():
    if request.method == 'POST':
        u, p = request.form['username'], request.form['password']
        conn = get_db_connection()
        cur = conn.cursor()
        # В PostgreSQL используем %s
        cur.execute('SELECT id, username FROM users WHERE username=%s AND password=%s', (u, p))
        user = cur.fetchone()
        cur.close()
        conn.close()
        if user:
            # user[0] это id, user[1] это username
            session['user_id'], session['user_name'] = user[0], user[1]
            return redirect(url_for('index'))
        return "Ошибка! Неверный логин или пароль. <a href='/login'>Назад</a>"
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register_logic():
    if request.method == 'POST':
        u, p = request.form['username'], request.form['password']
        conn = get_db_connection()
        try:
            cur = conn.cursor()
            cur.execute('INSERT INTO users (username, password) VALUES (%s, %s)', (u, p))
            conn.commit()
            cur.close()
            return redirect(url_for('login_logic'))
        except Exception as e:
            logging.error(f"Registration error: {e}")
            return f"Логин занят или ошибка базы! <a href='/register'>Назад</a>"
        finally:
            conn.close()
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login_logic'))

@app.route('/level/<int:id>')
def show_level(id):
    if 'user_id' not in session: return redirect(url_for('login_logic'))
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT COUNT(DISTINCT situation_text) FROM results WHERE user_id = %s AND score >= 60', (session['user_id'],))
    res = cur.fetchone()
    unlocked = (res[0] if res else 0) + 1
    cur.close()
    conn.close()
    
    if id + 1 > unlocked: return redirect(url_for('index'))
    return render_template('game.html', scenario=SCENARIOS[id], scen_id=id)

@app.route('/play', methods=['POST'])
def play():
    if 'user_id' not in session: return redirect(url_for('login_logic'))
    scen_id = int(request.form['scenario_id'])
    tactic = request.form['tactic'].lower()
    scen = SCENARIOS[scen_id]
    
    score = random.randint(10, 25)
    for word in scen['keywords']:
        if word in tactic: score += 40
    if score > 100: score = 100
    
    is_win = score >= 60
    result_text = scen['win'] if is_win else scen['loss']
    status = "ТРИУМФ" if is_win else "ПРОВАЛ"
    
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute('INSERT INTO results (user_id, situation_text, tactic_text, score, result_message) VALUES (%s,%s,%s,%s,%s)',
                       (session['user_id'], scen['title'], tactic, score, result_text))
        conn.commit()
        cur.close()
    except Exception as e:
        logging.error(f"Database error in play: {e}")
    finally:
        conn.close()
    
    return render_template('result.html', score=score, msg=result_text, status=status, title=scen['title'], is_win=is_win)

@app.route('/leaderboard')
def leaderboard():
    if 'user_id' not in session: return redirect(url_for('login_logic'))
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('''
        SELECT u.username, MAX(r.score) as best_score, r.situation_text 
        FROM results r 
        JOIN users u ON r.user_id = u.id 
        GROUP BY u.username, r.situation_text 
        ORDER BY best_score DESC LIMIT 10
    ''')
    rows = cur.fetchall()
    cur.close()
    conn.close()
    # Превращаем результат в список кортежей
    leader_data = [(r[0], r[1], r[2]) for r in rows]
    return render_template('leaderboard.html', tactics=leader_data)

if __name__ == '__main__':
    app.run(debug=True)