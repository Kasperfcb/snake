#!/usr/bin/env python3
import http.server

HTML = b'''<!DOCTYPE html>
<html lang="da">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Snake</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body {
      background: #1a1a2e;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      min-height: 100vh;
      font-family: \'Segoe UI\', sans-serif;
      color: #eee;
    }
    h1 { font-size: 2.5rem; margin-bottom: 12px; color: #4ecca3; letter-spacing: 4px; text-transform: uppercase; }
    #scoreboard { display: flex; gap: 40px; margin-bottom: 20px; font-size: 1rem; color: #aaa; }
    #scoreboard span { color: #4ecca3; font-weight: bold; font-size: 1.2rem; }
    canvas { border: 3px solid #4ecca3; border-radius: 6px; box-shadow: 0 0 30px rgba(78,204,163,0.3); }
    #overlay { position: absolute; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 16px; }
    #message { font-size: 2rem; font-weight: bold; color: #4ecca3; }
    #sub-message { font-size: 1rem; color: #aaa; }
    button { margin-top: 8px; padding: 12px 32px; font-size: 1rem; background: #4ecca3; color: #1a1a2e; border: none; border-radius: 4px; cursor: pointer; font-weight: bold; letter-spacing: 1px; transition: background 0.2s; }
    button:hover { background: #38b28e; }
    #controls { margin-top: 20px; font-size: 0.8rem; color: #555; text-align: center; }
    #dpad { display: grid; grid-template-columns: repeat(3, 52px); grid-template-rows: repeat(3, 52px); gap: 4px; margin-top: 16px; }
    .dpad-btn { background: #222244; border: 2px solid #4ecca3; border-radius: 6px; color: #4ecca3; font-size: 1.4rem; cursor: pointer; display: flex; align-items: center; justify-content: center; user-select: none; transition: background 0.1s; }
    .dpad-btn:active { background: #4ecca3; color: #1a1a2e; }
    .dpad-empty { visibility: hidden; }
    .wrapper { position: relative; }
  </style>
</head>
<body>
  <h1>Snake</h1>
  <div id="scoreboard">Score: <span id="score">0</span>&nbsp;&nbsp; Bedst: <span id="high-score">0</span></div>
  <div class="wrapper">
    <canvas id="canvas" width="400" height="400"></canvas>
    <div id="overlay">
      <div id="message">Snake</div>
      <div id="sub-message">Klik Start eller tryk en piletast</div>
      <button id="start-btn">Start spil</button>
    </div>
  </div>
  <div id="controls">Piletaster / WASD &nbsp;|&nbsp; P = Pause</div>
  <div id="dpad">
    <div class="dpad-empty"></div>
    <button class="dpad-btn" id="btn-up">&#9650;</button>
    <div class="dpad-empty"></div>
    <button class="dpad-btn" id="btn-left">&#9664;</button>
    <div class="dpad-empty"></div>
    <button class="dpad-btn" id="btn-right">&#9654;</button>
    <div class="dpad-empty"></div>
    <button class="dpad-btn" id="btn-down">&#9660;</button>
    <div class="dpad-empty"></div>
  </div>
  <script>
    const canvas = document.getElementById(\'canvas\');
    const ctx = canvas.getContext(\'2d\');
    const overlay = document.getElementById(\'overlay\');
    const message = document.getElementById(\'message\');
    const subMessage = document.getElementById(\'sub-message\');
    const startBtn = document.getElementById(\'start-btn\');
    const scoreEl = document.getElementById(\'score\');
    const highScoreEl = document.getElementById(\'high-score\');

    const GRID = 20;
    const COLS = canvas.width / GRID;
    const ROWS = canvas.height / GRID;
    const SPEED = 120;

    let snake, dir, nextDir, food, score, highScore, gameLoop, running, paused;

    highScore = parseInt(localStorage.getItem(\'snakeHighScore\') || \'0\');
    highScoreEl.textContent = highScore;

    function init() {
      snake = [{x:10,y:10},{x:9,y:10},{x:8,y:10}];
      dir = {x:1,y:0};
      nextDir = {x:1,y:0};
      score = 0;
      scoreEl.textContent = 0;
      spawnFood();
    }

    function spawnFood() {
      let pos;
      do {
        pos = { x: Math.floor(Math.random()*COLS), y: Math.floor(Math.random()*ROWS) };
      } while (snake.some(s => s.x===pos.x && s.y===pos.y));
      food = pos;
    }

    function tick() {
      if (paused) return;
      dir = nextDir;
      const head = {x: snake[0].x+dir.x, y: snake[0].y+dir.y};
      if (head.x<0||head.x>=COLS||head.y<0||head.y>=ROWS) return gameOver();
      if (snake.some(s=>s.x===head.x&&s.y===head.y)) return gameOver();
      snake.unshift(head);
      if (head.x===food.x&&head.y===food.y) {
        score++;
        scoreEl.textContent = score;
        if (score>highScore) {
          highScore=score;
          highScoreEl.textContent=highScore;
          localStorage.setItem(\'snakeHighScore\',highScore);
        }
        spawnFood();
      } else {
        snake.pop();
      }
      draw();
    }

    function draw() {
      ctx.fillStyle=\'#0f0f1a\';
      ctx.fillRect(0,0,canvas.width,canvas.height);
      ctx.fillStyle=\'#1e1e3a\';
      for(let x=0;x<COLS;x++) for(let y=0;y<ROWS;y++)
        ctx.fillRect(x*GRID+GRID/2-1,y*GRID+GRID/2-1,2,2);
      ctx.fillStyle=\'#ff6b6b\';
      ctx.beginPath();
      ctx.arc(food.x*GRID+GRID/2,food.y*GRID+GRID/2,GRID/2-2,0,Math.PI*2);
      ctx.fill();
      snake.forEach((seg,i) => {
        const ratio=1-(i/snake.length)*0.5;
        ctx.fillStyle=`rgba(78,204,163,${ratio})`;
        const p=i===0?1:2;
        ctx.beginPath();
        ctx.roundRect(seg.x*GRID+p,seg.y*GRID+p,GRID-p*2,GRID-p*2,i===0?5:3);
        ctx.fill();
      });
      const h=snake[0];
      ctx.fillStyle=\'#1a1a2e\';
      const ex=h.x*GRID+GRID/2+dir.y*3, ey=h.y*GRID+GRID/2+dir.x*3, off=3;
      ctx.beginPath();
      ctx.arc(ex+dir.x*2-dir.y*off,ey+dir.y*2-dir.x*off,2,0,Math.PI*2);
      ctx.arc(ex+dir.x*2+dir.y*off,ey+dir.y*2+dir.x*off,2,0,Math.PI*2);
      ctx.fill();
    }

    function gameOver() {
      clearInterval(gameLoop);
      running=false;
      message.textContent=\'Game Over!\';
      subMessage.textContent=`Score: ${score}`;
      startBtn.textContent=\'Spil igen\';
      overlay.style.display=\'flex\';
    }

    function startGame() {
      overlay.style.display=\'none\';
      init();
      running=true;
      paused=false;
      clearInterval(gameLoop);
      gameLoop=setInterval(tick,SPEED);
      draw();
    }

    const moves = {
      ArrowUp:{x:0,y:-1},w:{x:0,y:-1},
      ArrowDown:{x:0,y:1},s:{x:0,y:1},
      ArrowLeft:{x:-1,y:0},a:{x:-1,y:0},
      ArrowRight:{x:1,y:0},d:{x:1,y:0},
    };

    function applyMove(m) {
      if(!running) startGame();
      if(paused) return;
      if(!(m.x===-dir.x&&m.y===-dir.y)) nextDir=m;
    }

    document.addEventListener(\'keydown\', e => {
      if([\'ArrowUp\',\'ArrowDown\',\'ArrowLeft\',\'ArrowRight\',\'w\',\'a\',\'s\',\'d\',\' \'].includes(e.key))
        e.preventDefault();
      if(e.key===\'p\'||e.key===\'P\') {
        if(!running) return;
        paused=!paused;
        if(paused) {
          message.textContent=\'Pause\';
          subMessage.textContent=\'Tryk P for at forsts\\u00e6tte\';
          startBtn.style.display=\'none\';
          overlay.style.display=\'flex\';
        } else {
          overlay.style.display=\'none\';
          startBtn.style.display=\'\';
        }
        return;
      }
      const m=moves[e.key];
      if(m) applyMove(m);
    });

    document.getElementById(\'btn-up\').addEventListener(\'click\',()=>applyMove({x:0,y:-1}));
    document.getElementById(\'btn-down\').addEventListener(\'click\',()=>applyMove({x:0,y:1}));
    document.getElementById(\'btn-left\').addEventListener(\'click\',()=>applyMove({x:-1,y:0}));
    document.getElementById(\'btn-right\').addEventListener(\'click\',()=>applyMove({x:1,y:0}));
    startBtn.addEventListener(\'click\', startGame);
  </script>
</body>
</html>'''

class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', len(HTML))
        self.end_headers()
        self.wfile.write(HTML)
    def log_message(self, *args):
        pass

http.server.HTTPServer(('', 3000), Handler).serve_forever()
