const canvas = document.getElementById("fireworks");
const ctx = canvas.getContext("2d");

let width, height;
let fireworks = [];
let particles = [];

function resizeCanvas() {
    width = canvas.width = window.innerWidth;
    height = canvas.height = window.innerHeight;
}

window.addEventListener("resize", resizeCanvas);
resizeCanvas();

const colors = [
    "#FFD700",
    "#FF1744",
    "#00E5FF",
    "#FF00FF",
    "#7CFF00",
    "#FFFFFF",
    "#FF8C00",
    "#A855F7"
];

class Firework {
    constructor() {
        this.x = Math.random() * width;
        this.y = height;
        this.targetY = Math.random() * height * 0.55 + 40;
        this.speed = Math.random() * 4 + 7;
        this.color = colors[Math.floor(Math.random() * colors.length)];
        this.exploded = false;
    }

    update() {
        this.y -= this.speed;

        if (this.y <= this.targetY) {
            this.exploded = true;
            explode(this.x, this.y, this.color);
        }
    }

    draw() {
        ctx.save();
        ctx.shadowBlur = 30;
        ctx.shadowColor = this.color;
        ctx.fillStyle = "#FFFFFF";

        ctx.beginPath();
        ctx.arc(this.x, this.y, 4, 0, Math.PI * 2);
        ctx.fill();

        ctx.restore();
    }
}

class Particle {
    constructor(x, y, color) {
        this.x = x;
        this.y = y;
        this.color = color;

        const angle = Math.random() * Math.PI * 2;
        const speed = Math.random() * 7 + 1;

        this.speedX = Math.cos(angle) * speed;
        this.speedY = Math.sin(angle) * speed;

        this.alpha = 1;
        this.decay = Math.random() * 0.012 + 0.006;
        this.radius = Math.random() * 3 + 1;
        this.gravity = 0.045;
    }

    update() {
        this.x += this.speedX;
        this.y += this.speedY;

        this.speedX *= 0.985;
        this.speedY *= 0.985;

        this.speedY += this.gravity;
        this.alpha -= this.decay;
    }

    draw() {
        ctx.save();

        ctx.globalAlpha = Math.max(this.alpha, 0);
        ctx.shadowBlur = 30;
        ctx.shadowColor = this.color;
        ctx.fillStyle = this.color;

        ctx.beginPath();
        ctx.arc(this.x, this.y, this.radius, 0, Math.PI * 2);
        ctx.fill();

        ctx.restore();
    }
}

function explode(x, y, color) {
    const numberOfParticles = 120;

    for (let i = 0; i < numberOfParticles; i++) {
        particles.push(new Particle(x, y, color));
    }

    // Extra white and golden sparkles
    for (let i = 0; i < 35; i++) {
        particles.push(
            new Particle(
                x,
                y,
                Math.random() > 0.5 ? "#FFFFFF" : "#FFD700"
            )
        );
    }
}

function createFirework() {
    fireworks.push(new Firework());
}

function animate() {
    requestAnimationFrame(animate);

    ctx.globalCompositeOperation = "source-over";
    ctx.fillStyle = "rgba(8, 6, 17, 0.16)";
    ctx.fillRect(0, 0, width, height);

    // Make overlapping fireworks glow more brightly
    ctx.globalCompositeOperation = "lighter";

    fireworks.forEach((firework, index) => {
        firework.update();
        firework.draw();

        if (firework.exploded) {
            fireworks.splice(index, 1);
        }
    });

    particles.forEach((particle, index) => {
        particle.update();
        particle.draw();

        if (particle.alpha <= 0) {
            particles.splice(index, 1);
        }
    });

    ctx.globalCompositeOperation = "source-over";
}

// Launch fireworks continuously
setInterval(createFirework, 350);

// Start with several fireworks immediately
for (let i = 0; i < 6; i++) {
    setTimeout(createFirework, i * 250);
}

animate();