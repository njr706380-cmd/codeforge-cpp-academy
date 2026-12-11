const canvas = document.getElementById('neural-bg');
const ctx = canvas.getContext('2d');

let width, height;
let particles = [];

function resize() {
    width = canvas.width = window.innerWidth;
    height = canvas.height = window.innerHeight;
}
window.addEventListener('resize', resize);
resize();

// إنشاء الجزيئات (Particles)
const particleCount = Math.min(Math.floor(width / 15), 70);
for (let i = 0; i < particleCount; i++) {
    particles.push({
        x: Math.random() * width,
        y: Math.random() * height,
        vx: (Math.random() - 0.5) * 0.5,
        vy: (Math.random() - 0.5) * 0.5,
        radius: Math.random() * 1.5 + 1
    });
}

function animate() {
    requestAnimationFrame(animate);
    ctx.clearRect(0, 0, width, height);

    particles.forEach((p, index) => {
        // حركة النقطة
        p.x += p.vx;
        p.y += p.vy;

        // ارتداد من حواف الشاشة
        if (p.x < 0 || p.x > width) p.vx *= -1;
        if (p.y < 0 || p.y > height) p.vy *= -1;

        // رسم النقطة
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(56, 232, 255, 0.4)'; // AI Cyan
        ctx.fill();

        // رسم الخطوط بين النقاط القريبة
        for (let j = index + 1; j < particles.length; j++) {
            const p2 = particles[j];
            const dist = Math.hypot(p.x - p2.x, p.y - p2.y);
            
            if (dist < 120) {
                ctx.beginPath();
                ctx.moveTo(p.x, p.y);
                ctx.lineTo(p2.x, p2.y);
                ctx.strokeStyle = `rgba(155, 114, 255, ${1 - dist / 120})`; // Neural Purple
                ctx.lineWidth = 0.5;
                ctx.stroke();
            }
        }
    });
}
animate();
