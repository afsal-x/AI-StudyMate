from flask import Flask, render_template_string

app = Flask(__name__)

HOME_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<title>AI StudyMate | Smart Study Planner</title>

<style>

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
    font-family: Inter, Arial, sans-serif;
}

body {
    background: #070811;
    color: white;
    overflow-x: hidden;
}


/* =========================
   BACKGROUND
========================= */

.bg {
    position: fixed;
    inset: 0;
    overflow: hidden;
    pointer-events: none;
    z-index: -2;
}

.glow {
    position: absolute;
    width: 500px;
    height: 500px;
    border-radius: 50%;
    filter: blur(120px);
    opacity: .25;
}

.glow.one {
    background: #6c4cff;
    top: -200px;
    left: -150px;
}

.glow.two {
    background: #00c8ff;
    right: -200px;
    top: 250px;
}

.glow.three {
    background: #8b5cf6;
    left: 40%;
    bottom: -300px;
}

.grid {
    position: absolute;
    inset: 0;

    background-image:
        linear-gradient(
            rgba(255,255,255,.025) 1px,
            transparent 1px
        ),
        linear-gradient(
            90deg,
            rgba(255,255,255,.025) 1px,
            transparent 1px
        );

    background-size: 55px 55px;

    mask-image:
        linear-gradient(
            to bottom,
            black,
            transparent 85%
        );
}


/* =========================
   NAVBAR
========================= */

nav {
    width: 100%;
    height: 78px;

    display: flex;
    align-items: center;
    justify-content: space-between;

    padding: 0 7%;

    border-bottom:
        1px solid rgba(255,255,255,.06);

    background:
        rgba(7,8,17,.55);

    backdrop-filter: blur(18px);

    position: relative;
    z-index: 10;
}


/* LOGO */

.logo {
    display: flex;
    align-items: center;
    gap: 12px;

    font-size: 20px;
    font-weight: 800;

    letter-spacing: .4px;
}


/* BOOK LOGO */

.logo-icon {
    width: 40px;
    height: 40px;

    border-radius: 12px;

    display: grid;
    place-items: center;

    background:
        linear-gradient(
            135deg,
            #7657ff,
            #16c7ff
        );

    box-shadow:
        0 0 30px
        rgba(106,81,255,.45);

    position: relative;

    overflow: hidden;
}


/* Open Book */

.book {
    position: relative;

    width: 25px;
    height: 19px;

    display: flex;

    filter:
        drop-shadow(
            0 2px 4px
            rgba(0,0,0,.25)
        );
}


/* LEFT PAGE */

.book-left {
    width: 13px;
    height: 18px;

    background: #ffffff;

    border-radius:
        4px 1px 2px 5px;

    transform:
        skewY(5deg);

    position: relative;
}


/* RIGHT PAGE */

.book-right {
    width: 13px;
    height: 18px;

    background: #e9e7ff;

    border-radius:
        1px 4px 5px 2px;

    transform:
        skewY(-5deg);

    position: relative;
}


/* BOOK CENTER */

.book-center {
    position: absolute;

    left: 50%;
    top: 2px;

    width: 2px;
    height: 16px;

    background:
        #7661dc;

    transform:
        translateX(-50%);

    z-index: 2;
}


/* BOOK LINES */

.book-left::after,
.book-right::after {
    content: "";

    position: absolute;

    left: 3px;
    right: 3px;

    top: 5px;

    height: 2px;

    background:
        rgba(118,97,220,.25);

    box-shadow:
        0 4px 0
        rgba(118,97,220,.2),

        0 8px 0
        rgba(118,97,220,.15);
}


/* SMALL STUDY SPARK */

.study-spark {
    position: absolute;

    right: 4px;
    top: 3px;

    width: 5px;
    height: 5px;

    background: white;

    transform:
        rotate(45deg);

    box-shadow:
        0 0 7px white;

    animation:
        spark 2s ease-in-out infinite;
}

@keyframes spark {

    0%,100% {
        opacity: .5;
        transform:
            rotate(45deg)
            scale(.7);
    }

    50% {
        opacity: 1;
        transform:
            rotate(45deg)
            scale(1);
    }

}


.nav-right {
    display: flex;
    align-items: center;
    gap: 28px;
}

.nav-link {
    color: #aeb1c5;
    text-decoration: none;
    font-size: 14px;
    transition: .25s;
}

.nav-link:hover {
    color: white;
}

.login-btn {
    text-decoration: none;
    color: white;

    padding:
        11px 21px;

    border-radius: 12px;

    font-size: 14px;
    font-weight: 700;

    background:
        rgba(255,255,255,.08);

    border:
        1px solid
        rgba(255,255,255,.12);

    transition: .3s;
}

.login-btn:hover {
    background: white;
    color: #080914;

    transform:
        translateY(-2px);
}


/* =========================
   HERO
========================= */

.hero {
    max-width: 1250px;

    margin: auto;

    min-height:
        calc(100vh - 78px);

    padding:
        85px 6% 80px;

    display: grid;

    grid-template-columns:
        1fr 1fr;

    align-items: center;

    gap: 70px;
}

.hero-left {
    animation:
        heroIn 1s ease forwards;
}

@keyframes heroIn {

    from {
        opacity: 0;
        transform:
            translateY(30px);
    }

    to {
        opacity: 1;
        transform:
            translateY(0);
    }

}


.badge {
    display: inline-flex;

    align-items: center;

    gap: 8px;

    padding:
        8px 14px;

    border-radius: 30px;

    background:
        rgba(124,92,255,.1);

    border:
        1px solid
        rgba(124,92,255,.25);

    color: #c5baff;

    font-size: 13px;

    margin-bottom: 25px;
}

.badge-dot {
    width: 7px;
    height: 7px;

    border-radius: 50%;

    background: #7c5cff;

    box-shadow:
        0 0 12px #7c5cff;
}


h1 {
    font-size:
        clamp(48px, 6vw, 78px);

    line-height: 1.02;

    letter-spacing: -4px;

    margin-bottom: 25px;
}

.gradient-text {
    background:
        linear-gradient(
            100deg,
            #ffffff 5%,
            #a996ff 48%,
            #43d8ff 95%
        );

    -webkit-background-clip: text;
    background-clip: text;

    color: transparent;
}

.hero-description {
    color: #9da1b8;

    font-size: 17px;

    line-height: 1.8;

    max-width: 570px;

    margin-bottom: 34px;
}

.hero-actions {
    display: flex;

    gap: 14px;

    flex-wrap: wrap;
}

.primary-btn {
    position: relative;

    overflow: hidden;

    text-decoration: none;

    color: white;

    padding:
        15px 25px;

    border-radius: 13px;

    font-size: 14px;

    font-weight: 800;

    background:
        linear-gradient(
            135deg,
            #7055ff,
            #287dff
        );

    box-shadow:
        0 15px 40px
        rgba(78,82,255,.3);

    transition: .3s;
}

.primary-btn::after {
    content: "";

    position: absolute;

    top: 0;
    left: -100%;

    width: 60%;
    height: 100%;

    background:
        linear-gradient(
            90deg,
            transparent,
            rgba(255,255,255,.3),
            transparent
        );

    transform:
        skewX(-20deg);

    transition: .7s;
}

.primary-btn:hover::after {
    left: 140%;
}

.primary-btn:hover {
    transform:
        translateY(-3px);

    box-shadow:
        0 20px 50px
        rgba(78,82,255,.45);
}

.secondary-btn {
    text-decoration: none;

    color: #d8d9e5;

    padding:
        15px 25px;

    border-radius: 13px;

    font-size: 14px;

    font-weight: 700;

    border:
        1px solid
        rgba(255,255,255,.1);

    background:
        rgba(255,255,255,.035);

    transition: .3s;
}

.secondary-btn:hover {
    background:
        rgba(255,255,255,.08);

    transform:
        translateY(-3px);
}


/* =========================
   STATS
========================= */

.stats {
    display: flex;

    gap: 30px;

    margin-top: 45px;
}

.stat {
    border-left:
        1px solid
        rgba(255,255,255,.12);

    padding-left: 15px;
}

.stat strong {
    display: block;

    font-size: 19px;

    margin-bottom: 5px;
}

.stat span {
    color: #777c96;

    font-size: 12px;
}


/* =========================
   DASHBOARD
========================= */

.hero-right {
    position: relative;

    animation:
        dashboardIn 1.2s ease forwards;
}

@keyframes dashboardIn {

    from {
        opacity: 0;

        transform:
            translateX(40px)
            scale(.96);
    }

    to {
        opacity: 1;

        transform:
            translateX(0)
            scale(1);
    }

}

.dashboard-glow {
    position: absolute;

    width: 350px;
    height: 350px;

    background: #6b52ff;

    filter: blur(130px);

    opacity: .25;

    top: 15%;
    left: 20%;

    z-index: -1;
}

.dashboard {
    border-radius: 25px;

    border:
        1px solid
        rgba(255,255,255,.11);

    background:
        rgba(17,18,32,.76);

    backdrop-filter:
        blur(25px);

    box-shadow:
        0 40px 100px
        rgba(0,0,0,.5),

        inset 0 1px 0
        rgba(255,255,255,.05);

    padding: 22px;

    transform:
        perspective(1000px)
        rotateY(-5deg)
        rotateX(2deg);

    transition: .5s;
}

.dashboard:hover {
    transform:
        perspective(1000px)
        rotateY(0)
        rotateX(0);
}

.dash-top {
    display: flex;

    justify-content:
        space-between;

    align-items: center;

    padding-bottom: 18px;

    border-bottom:
        1px solid
        rgba(255,255,255,.07);
}

.dash-title {
    font-size: 14px;

    font-weight: 800;
}

.online {
    display: flex;

    align-items: center;

    gap: 7px;

    color: #8f93aa;

    font-size: 11px;
}

.online i {
    width: 7px;
    height: 7px;

    border-radius: 50%;

    background: #55e69b;

    box-shadow:
        0 0 12px
        #55e69b;
}


/* =========================
   GREETING
========================= */

.welcome-box {
    padding:
        22px 0;
}

.small-label {
    color: #8e92a9;

    font-size: 11px;

    margin-bottom: 7px;

    letter-spacing: 1.5px;

    font-weight: 700;

    transition:
        opacity .3s ease;
}

.welcome-box h2 {
    font-size: 25px;

    margin-bottom: 7px;
}

.welcome-box p {
    color: #777c94;

    font-size: 12px;
}


/* =========================
   PROGRESS
========================= */

.progress-box {
    background:
        rgba(255,255,255,.035);

    border:
        1px solid
        rgba(255,255,255,.06);

    border-radius: 17px;

    padding: 17px;

    margin-bottom: 14px;
}

.progress-header {
    display: flex;

    justify-content:
        space-between;

    margin-bottom: 12px;
}

.progress-header span:first-child {
    font-size: 12px;

    color: #b8bbca;
}

.progress-header span:last-child {
    color: #9d88ff;

    font-size: 12px;

    font-weight: 700;
}

.bar {
    width: 100%;

    height: 7px;

    border-radius: 10px;

    background:
        rgba(255,255,255,.07);

    overflow: hidden;
}

.bar-fill {
    height: 100%;

    width: 72%;

    border-radius: inherit;

    background:
        linear-gradient(
            90deg,
            #7558ff,
            #32cfff
        );

    box-shadow:
        0 0 15px
        rgba(86,116,255,.5);

    animation:
        progress 1.8s ease;
}

@keyframes progress {

    from {
        width: 0;
    }

    to {
        width: 72%;
    }

}


/* =========================
   TASKS
========================= */

.tasks {
    display: grid;

    gap: 9px;
}

.task {
    display: flex;

    align-items: center;

    gap: 12px;

    padding: 13px;

    border-radius: 13px;

    background:
        rgba(255,255,255,.025);

    border:
        1px solid
        rgba(255,255,255,.05);
}

.task-icon {
    width: 35px;
    height: 35px;

    border-radius: 10px;

    display: grid;

    place-items: center;

    background:
        rgba(111,84,255,.12);

    color: #a997ff;

    font-size: 14px;
}

.task-info {
    flex: 1;
}

.task-info strong {
    display: block;

    font-size: 12px;

    margin-bottom: 4px;
}

.task-info span {
    color: #6f738a;

    font-size: 10px;
}

.check {
    width: 19px;
    height: 19px;

    border-radius: 50%;

    border:
        1px solid
        rgba(255,255,255,.13);
}

.check.done {
    background:
        linear-gradient(
            135deg,
            #6c54ff,
            #36cfff
        );

    border: none;

    position: relative;
}

.check.done::after {
    content: "✓";

    position: absolute;

    font-size: 11px;

    left: 4px;
    top: 1px;

    color: white;
}


/* =========================
   FLOATING AI CARD
========================= */

.floating-card {
    position: absolute;

    right: -35px;
    top: 65px;

    padding:
        12px 15px;

    border-radius: 14px;

    background:
        rgba(20,21,37,.85);

    border:
        1px solid
        rgba(255,255,255,.1);

    backdrop-filter:
        blur(15px);

    box-shadow:
        0 20px 50px
        rgba(0,0,0,.35);

    animation:
        float 4s ease-in-out infinite;
}

.floating-card div {
    display: flex;

    align-items: center;

    gap: 9px;
}

.ai-icon {
    width: 29px;
    height: 29px;

    display: grid;

    place-items: center;

    border-radius: 9px;

    background:
        linear-gradient(
            135deg,
            #6d53ff,
            #2ccfff
        );
}

.floating-card strong {
    display: block;

    font-size: 10px;
}

.floating-card span {
    color: #72768b;

    font-size: 9px;
}

@keyframes float {

    0%,100% {
        transform:
            translateY(0);
    }

    50% {
        transform:
            translateY(-10px);
    }

}


/* =========================
   FEATURES
========================= */

.features {
    max-width: 1250px;

    margin: 0 auto;

    padding:
        80px 6% 110px;
}

.section-heading {
    text-align: center;

    max-width: 650px;

    margin:
        0 auto 45px;
}

.section-heading span {
    color: #907cff;

    font-size: 12px;

    font-weight: 800;

    letter-spacing: 2px;

    text-transform:
        uppercase;
}

.section-heading h2 {
    font-size: 38px;

    letter-spacing: -1.5px;

    margin:
        12px 0;
}

.section-heading p {
    color: #85899f;

    line-height: 1.7;

    font-size: 14px;
}

.feature-grid {
    display: grid;

    grid-template-columns:
        repeat(3,1fr);

    gap: 17px;
}

.feature {
    padding: 28px;

    min-height: 210px;

    border-radius: 20px;

    border:
        1px solid
        rgba(255,255,255,.07);

    background:
        rgba(255,255,255,.025);

    transition: .35s;
}

.feature:hover {
    transform:
        translateY(-7px);

    background:
        rgba(255,255,255,.045);

    border-color:
        rgba(125,101,255,.25);

    box-shadow:
        0 25px 60px
        rgba(0,0,0,.25);
}

.feature-icon {
    width: 44px;
    height: 44px;

    border-radius: 13px;

    display: grid;

    place-items: center;

    background:
        rgba(108,82,255,.12);

    color: #a996ff;

    font-size: 18px;

    margin-bottom: 22px;
}

.feature h3 {
    font-size: 16px;

    margin-bottom: 10px;
}

.feature p {
    color: #777b91;

    font-size: 13px;

    line-height: 1.7;
}


/* =========================
   FOOTER
========================= */

footer {
    border-top:
        1px solid
        rgba(255,255,255,.06);

    padding:
        30px 7%;

    display: flex;

    justify-content:
        space-between;

    color: #65697d;

    font-size: 12px;
}


/* =========================
   RESPONSIVE
========================= */

@media(max-width:950px) {

    .hero {
        grid-template-columns: 1fr;

        padding-top: 60px;
    }

    .hero-left {
        text-align: center;
    }

    .hero-description {
        margin-left: auto;
        margin-right: auto;
    }

    .hero-actions,
    .stats {
        justify-content: center;
    }

    .hero-right {
        max-width: 600px;

        width: 100%;

        margin: auto;
    }

    .feature-grid {
        grid-template-columns:
            1fr 1fr;
    }

    .floating-card {
        right: 0;
    }
}

@media(max-width:650px) {

    nav {
        padding: 0 5%;
    }

    .nav-link {
        display: none;
    }

    h1 {
        font-size: 48px;

        letter-spacing:
            -2.5px;
    }

    .hero {
        padding-left: 5%;
        padding-right: 5%;
    }

    .stats {
        gap: 18px;
    }

    .feature-grid {
        grid-template-columns:
            1fr;
    }

    .dashboard {
        transform: none;
    }

    .floating-card {
        display: none;
    }

    footer {
        flex-direction:
            column;

        gap: 10px;

        text-align: center;
    }

}

</style>
</head>


<body>


<!-- =========================
     BACKGROUND
========================= -->

<div class="bg">

    <div class="glow one"></div>

    <div class="glow two"></div>

    <div class="glow three"></div>

    <div class="grid"></div>

</div>


<!-- =========================
     NAVBAR
========================= -->

<nav>


    <div class="logo">


        <!-- BOOK LOGO -->

        <div class="logo-icon">

            <div class="book">

                <div class="book-left"></div>

                <div class="book-right"></div>

                <div class="book-center"></div>

                <div class="study-spark"></div>

            </div>

        </div>


        AI StudyMate


    </div>


    <div class="nav-right">


        <a
            href="#features"
            class="nav-link"
        >
            Features
        </a>


        <a
            href="#planner"
            class="nav-link"
        >
            How it works
        </a>


        <a
            href="/login"
            class="login-btn"
        >
            Login
        </a>


    </div>

</nav>


<!-- =========================
     HERO
========================= -->

<section
    class="hero"
    id="planner"
>


    <div class="hero-left">


        <div class="badge">

            <span class="badge-dot"></span>

            AI-powered personalized learning

        </div>


        <h1>

            Study smarter.<br>

            <span class="gradient-text">
                Achieve more.
            </span>

        </h1>


        <p class="hero-description">

            AI StudyMate creates a personalized study plan
            based on your subjects, deadlines, difficulty
            levels and available study time — so you always
            know what to study next.

        </p>


        <div class="hero-actions">


            <a
                href="/login"
                class="primary-btn"
            >
                Get Started&nbsp; →
            </a>


            <a
                href="#features"
                class="secondary-btn"
            >
                Explore Features
            </a>


        </div>


        <div class="stats">


            <div class="stat">

                <strong>
                    AI
                </strong>

                <span>
                    Smart Planning
                </span>

            </div>


            <div class="stat">

                <strong>
                    24/7
                </strong>

                <span>
                    Study Assistant
                </span>

            </div>


            <div class="stat">

                <strong>
                    100%
                </strong>

                <span>
                    Personalized
                </span>

            </div>


        </div>


    </div>


    <!-- =========================
         DASHBOARD
    ========================= -->

    <div class="hero-right">


        <div class="dashboard-glow"></div>


        <div class="floating-card">


            <div>


                <div class="ai-icon">
                    AI
                </div>


                <div>

                    <strong>
                        AI Recommendation
                    </strong>

                    <span>
                        Focus on Cryptography
                    </span>

                </div>


            </div>


        </div>


        <div class="dashboard">


            <div class="dash-top">


                <div class="dash-title">
                    My Study Dashboard
                </div>


                <div class="online">

                    <i></i>

                    AI Active

                </div>


            </div>


            <!-- DYNAMIC GREETING -->

            <div class="welcome-box">


                <div
                    class="small-label"
                    id="greeting"
                >
                    GOOD EVENING
                </div>


                <h2>
                    Ready to learn?
                </h2>


                <p>
                    Your personalized plan is waiting for you.
                </p>


            </div>


            <!-- PROGRESS -->

            <div class="progress-box">


                <div class="progress-header">

                    <span>
                        Weekly Progress
                    </span>

                    <span>
                        72%
                    </span>

                </div>


                <div class="bar">

                    <div class="bar-fill"></div>

                </div>


            </div>


            <!-- TASKS -->

            <div class="tasks">


                <div class="task">


                    <div class="task-icon">
                        ⌘
                    </div>


                    <div class="task-info">

                        <strong>
                            Cryptography
                        </strong>

                        <span>
                            45 min · High Priority
                        </span>

                    </div>


                    <div class="check done"></div>


                </div>


                <div class="task">


                    <div class="task-icon">
                        ◈
                    </div>


                    <div class="task-info">

                        <strong>
                            Software Engineering
                        </strong>

                        <span>
                            30 min · Medium Priority
                        </span>

                    </div>


                    <div class="check"></div>


                </div>


                <div class="task">


                    <div class="task-icon">
                        ◇
                    </div>


                    <div class="task-info">

                        <strong>
                            Python Practice
                        </strong>

                        <span>
                            60 min · Today's Goal
                        </span>

                    </div>


                    <div class="check"></div>


                </div>


            </div>


        </div>


    </div>


</section>


<!-- =========================
     FEATURES
========================= -->

<section
    class="features"
    id="features"
>


    <div class="section-heading">


        <span>
            Everything you need
        </span>


        <h2>
            Your study life, organized.
        </h2>


        <p>

            AI StudyMate helps you turn your goals
            into a clear, realistic and personalized
            study routine.

        </p>


    </div>


    <div class="feature-grid">


        <div class="feature">


            <div class="feature-icon">
                ✎
            </div>


            <h3>
                AI Personalized Plans
            </h3>


            <p>

                Get study schedules created around
                your subjects, priorities, difficulty
                and available time.

            </p>


        </div>


        <div class="feature">


            <div class="feature-icon">
                ◷
            </div>


            <h3>
                Smart Time Management
            </h3>


            <p>

                Organize your available study hours
                and make every session more productive.

            </p>


        </div>


        <div class="feature">


            <div class="feature-icon">
                ✓
            </div>


            <h3>
                Track Your Progress
            </h3>


            <p>

                Monitor completed topics, study
                sessions and your overall learning progress.

            </p>


        </div>


    </div>


</section>


<!-- =========================
     FOOTER
========================= -->

<footer>

    <span>
        © 2026 AI StudyMate
    </span>


    <span>
        Learn · Plan · Achieve
    </span>

</footer>


<!-- =========================
     DYNAMIC GREETING
========================= -->

<script>

function updateGreeting() {

    const greeting =
        document.getElementById("greeting");

    const now =
        new Date();

    const hour =
        now.getHours();


    let message;


    if (
        hour >= 5 &&
        hour < 12
    ) {

        message =
            "GOOD MORNING";

    }


    else if (
        hour >= 12 &&
        hour < 17
    ) {

        message =
            "GOOD AFTERNOON";

    }


    else {

        message =
            "GOOD EVENING";

    }


    greeting.textContent =
        message;

}


updateGreeting();


/*
   Update every minute so the
   greeting changes automatically
   even if the website stays open.
*/

setInterval(
    updateGreeting,
    60000
);

</script>


</body>
</html>
"""


# =========================
# LOGIN PAGE
# =========================

LOGIN_PAGE = """
<!DOCTYPE html>

<html lang="en">

<head>

<meta charset="UTF-8">

<meta
    name="viewport"
    content="width=device-width, initial-scale=1.0"
>

<title>
    Login | AI StudyMate
</title>


<style>

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
    font-family: Inter, Arial, sans-serif;
}

body {

    min-height: 100vh;

    background: #070811;

    color: white;

    overflow: hidden;
}


.background {

    position: fixed;

    inset: 0;

    overflow: hidden;

    z-index: -1;
}

.orb {

    position: absolute;

    border-radius: 50%;

    filter: blur(100px);

    opacity: .35;
}

.orb.one {

    width: 420px;
    height: 420px;

    background: #684cff;

    top: -180px;
    left: -130px;
}

.orb.two {

    width: 350px;
    height: 350px;

    background: #00cfff;

    right: -100px;
    bottom: -130px;
}

.grid {

    position: absolute;

    inset: 0;

    background-image:

        linear-gradient(
            rgba(255,255,255,.025) 1px,
            transparent 1px
        ),

        linear-gradient(
            90deg,
            rgba(255,255,255,.025) 1px,
            transparent 1px
        );

    background-size: 55px 55px;
}


.login-wrapper {

    min-height: 100vh;

    display: grid;

    grid-template-columns:
        1fr 430px;

    max-width: 1150px;

    margin: auto;

    padding: 40px;

    gap: 70px;

    align-items: center;
}


.brand-side {

    padding-left: 30px;
}

.brand {

    font-size: 13px;

    letter-spacing: 3px;

    color: #9b8aff;

    font-weight: 800;

    margin-bottom: 20px;
}

.brand-side h1 {

    font-size: 62px;

    line-height: 1;

    letter-spacing: -3px;

    margin-bottom: 22px;
}

.gradient {

    background:
        linear-gradient(
            100deg,
            #fff,
            #a994ff,
            #39d4ff
        );

    -webkit-background-clip: text;

    color: transparent;
}

.brand-side p {

    color: #888da5;

    max-width: 500px;

    line-height: 1.8;

    font-size: 15px;
}


/* LOGIN ORBIT */

.ai-orbit {

    width: 260px;
    height: 260px;

    border:
        1px solid
        rgba(135,112,255,.25);

    border-radius: 50%;

    margin-top: 45px;

    position: relative;

    display: grid;

    place-items: center;

    box-shadow:
        0 0 80px
        rgba(99,76,255,.12);
}

.ai-orbit::before,
.ai-orbit::after {

    content: "";

    position: absolute;

    border:
        1px solid
        rgba(60,204,255,.2);

    border-radius: 50%;
}

.ai-orbit::before {

    width: 190px;
    height: 190px;
}

.ai-orbit::after {

    width: 120px;
    height: 120px;
}


/* LOGIN BOOK */

.login-book {

    width: 70px;
    height: 54px;

    position: relative;

    display: flex;

    filter:
        drop-shadow(
            0 0 18px
            rgba(116,91,255,.55)
        );

    animation:
        bookFloat 3s ease-in-out infinite;
}

.login-book-left {

    width: 35px;
    height: 48px;

    background:
        linear-gradient(
            135deg,
            #ffffff,
            #dcd8ff
        );

    border-radius:
        10px 2px 3px 10px;

    transform:
        skewY(6deg);
}

.login-book-right {

    width: 35px;
    height: 48px;

    background:
        linear-gradient(
            225deg,
            #ffffff,
            #d9d6ff
        );

    border-radius:
        2px 10px 10px 3px;

    transform:
        skewY(-6deg);
}

.login-book-center {

    position: absolute;

    left: 50%;
    top: 3px;

    width: 3px;
    height: 46px;

    background: #806cff;

    transform:
        translateX(-50%);

    z-index: 2;
}

.login-book-left::after,
.login-book-right::after {

    content: "";

    position: absolute;

    left: 7px;
    right: 7px;

    top: 12px;

    height: 3px;

    background:
        rgba(112,92,225,.25);

    box-shadow:
        0 9px 0
        rgba(112,92,225,.18),

        0 18px 0
        rgba(112,92,225,.12);
}

@keyframes bookFloat {

    0%,100% {

        transform:
            translateY(0)
            rotate(0deg);

    }

    50% {

        transform:
            translateY(-8px)
            rotate(-2deg);

    }

}


/* CARD */

.card {

    padding: 35px;

    border-radius: 25px;

    background:
        rgba(17,18,31,.78);

    border:
        1px solid
        rgba(255,255,255,.1);

    backdrop-filter:
        blur(25px);

    box-shadow:
        0 35px 90px
        rgba(0,0,0,.45);
}

.card h2 {

    font-size: 27px;

    margin-bottom: 8px;
}

.card-sub {

    color: #777c94;

    font-size: 13px;

    margin-bottom: 28px;
}

.field {

    margin-bottom: 17px;
}

.field label {

    display: block;

    color: #aeb1c0;

    font-size: 12px;

    margin-bottom: 8px;
}

.field input {

    width: 100%;

    padding:
        14px 15px;

    border-radius: 12px;

    outline: none;

    color: white;

    background:
        rgba(255,255,255,.035);

    border:
        1px solid
        rgba(255,255,255,.09);

    transition: .25s;
}

.field input:focus {

    border-color:
        #7961ff;

    box-shadow:
        0 0 0 3px
        rgba(121,97,255,.1);
}

.sign-btn {

    width: 100%;

    padding: 15px;

    border: none;

    border-radius: 12px;

    color: white;

    font-weight: 800;

    cursor: pointer;

    margin-top: 8px;

    background:
        linear-gradient(
            135deg,
            #7255ff,
            #278bff
        );

    box-shadow:
        0 15px 35px
        rgba(79,84,255,.25);

    transition: .3s;
}

.sign-btn:hover {

    transform:
        translateY(-2px);

    box-shadow:
        0 20px 45px
        rgba(79,84,255,.4);
}

.back {

    display: block;

    text-align: center;

    margin-top: 22px;

    color: #777c92;

    text-decoration: none;

    font-size: 12px;
}

.back:hover {

    color: white;
}


@media(max-width:850px) {

    body {
        overflow-y: auto;
    }

    .login-wrapper {

        grid-template-columns: 1fr;

        padding: 25px;
    }

    .brand-side {

        display: none;
    }

    .card {

        max-width: 450px;

        width: 100%;

        margin: auto;
    }

}

</style>

</head>


<body>


<div class="background">

    <div class="orb one"></div>

    <div class="orb two"></div>

    <div class="grid"></div>

</div>


<div class="login-wrapper">


    <div class="brand-side">


        <div class="brand">
            AI STUDYMATE
        </div>


        <h1>

            Learn.<br>

            <span class="gradient">
                Plan. Achieve.
            </span>

        </h1>


        <p>

            Your intelligent study companion designed
            to help you organize your learning, build
            better habits and stay focused on your
            academic goals.

        </p>


        <div class="ai-orbit">


            <div class="login-book">


                <div
                    class="login-book-left"
                ></div>


                <div
                    class="login-book-right"
                ></div>


                <div
                    class="login-book-center"
                ></div>


            </div>


        </div>


    </div>


    <div class="card">


        <h2>
            Welcome back
        </h2>


        <p class="card-sub">

            Sign in to continue to your
            personalized study space.

        </p>


        <form
            onsubmit="login(event)"
        >


            <div class="field">

                <label>
                    Email address
                </label>

                <input
                    type="email"
                    placeholder="you@example.com"
                    required
                >

            </div>


            <div class="field">

                <label>
                    Password
                </label>

                <input
                    type="password"
                    placeholder="Enter your password"
                    required
                >

            </div>


            <button
                class="sign-btn"
                type="submit"
            >
                Sign In →
            </button>


        </form>


        <a
            href="/"
            class="back"
        >
            ← Back to AI StudyMate
        </a>


    </div>


</div>


<script>

function login(event) {

    event.preventDefault();

    const button =
        document.querySelector(".sign-btn");

    button.innerHTML =
        "Signing in...";


    setTimeout(() => {

        button.innerHTML =
            "Welcome ✓";

    }, 1000);

}

</script>


</body>

</html>
"""


# =========================
# ROUTES
# =========================

@app.route("/")
def home():

    return render_template_string(
        HOME_PAGE
    )


@app.route("/login")
def login():

    return render_template_string(
        LOGIN_PAGE
    )


# =========================
# RUN
# =========================

if __name__ == "__main__":

    app.run(
        debug=True
    )