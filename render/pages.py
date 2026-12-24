# Собирает HTML-страницы: python render/pages.py (из папки сайта)
F='<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600&display=swap">'
ICO="<link rel=\"icon\" href=\"data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 56 64'><path d='M26 10C18 0 2 4 2 22c0 12 5 16 7 26 1 8 3 13 7 13 6 0 4-20 10-22z' fill='%231d4fae'/><path d='M30 10C38 0 54 4 54 22c0 12-5 16-7 26-1 8-3 13-7 13-6 0-4-20-10-22z' fill='%235aa5e6'/></svg>\">"
# загрузка: при первом заходе и при обновлении страницы, но не при возврате с внутренних страниц
LOAD=''';try{const n=performance.getEntriesByType("navigation")[0];if((!sessionStorage.seen||n&&n.type==="reload")&&!location.hash&&!matchMedia("(prefers-reduced-motion:reduce)").matches)document.documentElement.classList.add("load");sessionStorage.seen=1}catch{}'''
LD='<div class="ld" aria-hidden="true"><i></i><i></i><b>0</b><canvas></canvas></div>\n'
def page(f,title,desc,body,foot=' class="pl"'):
    open(f+'.html','w',encoding='utf-8',newline='\n').write(f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="noindex">
{ICO}
{F}
<link rel="stylesheet" href="css/style.css">
<script>document.documentElement.classList.add("js"){LOAD if f=="index" else ""}</script>
</head>
<body data-page="{f}">
{LD if f=="index" else ""}<header></header>
<main>
{body}
</main>
<footer{foot}></footer>
<script src="js/clinic.js"></script>
{'<script src="js/tooth.js"></script>' if f=="index" else ""}
<script src="js/app.js"></script>
</body>
</html>
''')
QA='''<section class="band dark"><div class="top"><h2 class="rv">Вопросы пациентов</h2></div><div class="qa" id="qa"><div><h3></h3></div><div><p aria-live="polite"></p><div class="arr"><button class="rnd" id="qp" aria-label="Предыдущий вопрос">←</button><button class="rnd" id="qn" aria-label="Следующий вопрос">→</button></div></div></div></section>'''
page('index','Клиника: стоматология в Усть-Каменогорске','Стоматология в Усть-Каменогорске: лечение, имплантация, элайнеры, детский приём.',f'''<section class="hero">
<div class="ghost" data-name aria-hidden="true"></div>
<h1 class="rv">Лечим зубы <i>бережно</i> <br>и по плану</h1>
<p class="sub rv">От первой чистки до имплантации. Цену называем до начала лечения.</p>
<div class="tooth" role="img" aria-label="Стеклянный зуб из трёх частей"><canvas id="t3"></canvas>
<a class="pin" style="left:86%;top:22%" href="services.html#hygiene">Гигиена</a><a class="pin l" style="right:86%;top:44%" href="services.html#therapy">Лечение</a><a class="pin" style="left:80%;top:78%" href="implant.html">Имплантация</a></div>
<div class="side"><p class="rv">Стоматология<br>в центре города</p><span data-wa="Здравствуйте! Хочу записаться на приём.">Записаться на приём</span></div>
<a class="rnd" href="#uslugi" aria-label="К услугам">↓</a>
</section>
<section class="band" id="uslugi"><div class="mid"><h2 class="rv">От чистки до имплантации</h2><p class="lead rv">Выберите направление, чтобы узнать цену</p></div><div class="acc" id="acc"></div><div class="row c"><span data-wa="Здравствуйте! Хочу записаться на приём.">Записаться на приём</span><a class="link" href="prices.html">Все цены</a></div></section>
<section class="band fade"><div class="about"><div class="im zoom"><img src="img/about.webp" alt="Керамический и стеклянный зубы, стоматологическое зеркало" loading="lazy"></div><div><h2 class="rv">О нашей клинике</h2><p class="lead rv">Врачи разных специальностей вместе составляют план лечения. На консультации обсудим варианты, сроки и стоимость каждого этапа.</p><div class="facts" id="facts"></div></div></div></section>
<section class="band"><div class="top"><h2 class="rv">Наши врачи: <i>команда «<span data-name></span>»</i></h2><a class="link" href="doctors.html">Все врачи клиники</a></div><div class="docs" id="docs"></div><p class="note">Здесь будут фотографии врачей вашей клиники.</p></section>
<section class="band fanb"><div class="mid"><h2 class="rv">Как мы лечим<br>ваши зубы</h2><div class="arr" style="margin-top:22px"><button class="rnd" id="fp" aria-label="Назад">←</button><button class="rnd" id="fn" aria-label="Вперёд">→</button></div><p class="lead" id="fantext" aria-live="polite" style="margin-top:16px;min-height:1.45em"></p></div><div class="fan" id="fan"></div></section>
{QA}''','')
page('services','Услуги | Клиника','Услуги стоматологии и цены.','<section class="band page"><h1 class="rv">Услуги</h1><p class="lead rv">Под каждой услугой указаны цены и врач, который её ведёт.</p></section><section class="band" id="items" style="padding-block:20px 60px"></section>')
page('implant','Имплантация | Клиника','Имплантация зубов: этапы и цена.',f'''<section class="band page"><div class="split"><div><h1 class="rv">Имплантация <i>по шагам</i></h1><ol class="steps"><li><h3>Осмотр и снимок</h3><p>Врач смотрит, хватает ли кости, и составляет план с ценой.</p></li><li><h3>Установка импланта</h3><p>Под анестезией хирург ставит титановый винт. Он заменит корень зуба.</p></li><li><h3>Приживление</h3><p>Обычно занимает от трёх до шести месяцев.</p></li><li><h3>Коронка</h3><p>Крепим опору и коронку, цвет подбираем под соседние зубы.</p></li></ol></div><div class="im rv"><img src="img/t-implant.webp" alt="Имплант, абатмент и коронка"></div></div></section>
<section class="band dark sum"><h2 class="rv">Один зуб на импланте</h2><p class="big" id="sumtotal"></p><p class="lead muted">Весь путь от консультации до коронки. Точную сумму врач назовёт после снимка.</p><ul id="sumlines"></ul><div class="row"><span class="lt" data-wa="Здравствуйте! Хочу на консультацию по имплантации.">Записаться на консультацию</span></div></section>''','')
page('doctors','Врачи | Клиника','Врачи стоматологии: специализация, стаж и дни приёма.','<section class="band page"><h1 class="rv">Врачи</h1><p class="lead rv">Выберите врача и запишитесь через администратора. Вместо рисунков здесь будут фотографии.</p></section><section class="band" id="doclist" style="padding-block:20px 60px"></section>')
page('prices','Цены | Клиника','Цены на стоматологические услуги в тенге.','<section class="band page"><h1 class="rv">Цены</h1><p class="lead rv">Отметьте нужные услуги, сумма посчитается сама.</p><input class="find" id="find" type="search" placeholder="Например, коронка" aria-label="Найти услугу"></section><section class="band" style="padding-top:30px"><div class="price"><div id="pricelist"></div><aside class="cart"><p>Примерная сумма</p><output id="total"></output><p id="cartnote"></p><div id="cartbtn"></div></aside></div></section>')
page('contacts','Контакты | Клиника','Адреса филиалов, телефон и WhatsApp стоматологии.','<section class="band page"><h1 class="rv">Контакты</h1><p class="lead rv" style="margin-bottom:44px">Приходите в удобный филиал или напишите нам в WhatsApp.</p><div class="br" id="br"></div></section>')
