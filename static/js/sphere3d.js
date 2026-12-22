/**
 * StartupSphere AI — Full-Bleed 60fps 3D Hero Stage (Three.js)
 * Procedural studio reflection map + sculpted 4-point Brilean-style star
 * + orbital chrome satellites + mouse parallax + auto-pause offscreen.
 */
(function () {
    'use strict';

    const canvas = document.getElementById('hero-star-canvas');
    if (!canvas || typeof THREE === 'undefined') return;

    const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    let renderer;
    try {
        renderer = new THREE.WebGLRenderer({
            canvas,
            antialias: true,
            alpha: true,
            powerPreference: 'high-performance',
        });
    } catch (e) {
        return;
    }

    const parent = canvas.parentElement;
    function getSize() {
        return {
            w: parent ? parent.clientWidth : window.innerWidth,
            h: parent ? parent.clientHeight : window.innerHeight,
        };
    }

    let size = getSize();
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
    renderer.setSize(size.w, size.h, false);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.25;

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(42, size.w / size.h, 0.1, 60);
    camera.position.set(0, 0, 6.2);

    // Procedural Studio Environment Map (gives liquid chrome / anodized titanium reflections!)
    const pmrem = new THREE.PMREMGenerator(renderer);
    const envScene = new THREE.Scene();
    envScene.background = new THREE.Color(0x1a1918);

    const lightPanel1 = new THREE.Mesh(
        new THREE.PlaneGeometry(10, 10),
        new THREE.MeshBasicMaterial({ color: 0xf1ff66, side: THREE.DoubleSide })
    );
    lightPanel1.position.set(-6, 5, 4);
    lightPanel1.lookAt(0, 0, 0);
    envScene.add(lightPanel1);

    const lightPanel2 = new THREE.Mesh(
        new THREE.PlaneGeometry(10, 10),
        new THREE.MeshBasicMaterial({ color: 0xfe531d, side: THREE.DoubleSide })
    );
    lightPanel2.position.set(6, -4, 4);
    lightPanel2.lookAt(0, 0, 0);
    envScene.add(lightPanel2);

    const lightPanel3 = new THREE.Mesh(
        new THREE.PlaneGeometry(12, 6),
        new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide })
    );
    lightPanel3.position.set(0, 8, -2);
    lightPanel3.lookAt(0, 0, 0);
    envScene.add(lightPanel3);

    const envRT = pmrem.fromScene(envScene, 0.04);
    scene.environment = envRT.texture;
    pmrem.dispose();

    // Direct studio lights
    scene.add(new THREE.AmbientLight(0xffffff, 0.4));
    const keyLight = new THREE.DirectionalLight(0xffffff, 2.0);
    keyLight.position.set(4, 6, 5);
    scene.add(keyLight);

    const limeLight = new THREE.PointLight(0xf1ff66, 5, 18);
    limeLight.position.set(-4, 2.5, 3.5);
    scene.add(limeLight);

    const orangeLight = new THREE.PointLight(0xfe531d, 4, 18);
    orangeLight.position.set(4, -2.5, 3);
    scene.add(orangeLight);

    // Master hero sculpture positioned dynamically
    const heroGroup = new THREE.Group();
    scene.add(heroGroup);

    // Build smooth 4-point Brilean star monogram
    const shape = new THREE.Shape();
    const outerR = 1.95;
    const innerR = 0.48;
    for (let i = 0; i < 8; i++) {
        const angle = (i * Math.PI) / 4 - Math.PI / 2;
        const r = i % 2 === 0 ? outerR : innerR;
        const x = Math.cos(angle) * r;
        const y = Math.sin(angle) * r;
        if (i === 0) shape.moveTo(x, y);
        else {
            const prev = ((i - 1) * Math.PI) / 4 - Math.PI / 2;
            const mid = (prev + angle) / 2;
            shape.quadraticCurveTo(Math.cos(mid) * innerR * 0.85, Math.sin(mid) * innerR * 0.85, x, y);
        }
    }
    shape.closePath();

    const starGeom = new THREE.ExtrudeGeometry(shape, {
        depth: 0.42,
        bevelEnabled: true,
        bevelThickness: 0.24,
        bevelSize: 0.16,
        bevelSegments: 4,
        curveSegments: 20,
    });
    starGeom.center();

    // Liquid dark-titanium chrome material
    const starMat = new THREE.MeshStandardMaterial({
        color: 0x262523,
        metalness: 0.96,
        roughness: 0.12,
        envMapIntensity: 1.5,
    });
    const starMesh = new THREE.Mesh(starGeom, starMat);
    heroGroup.add(starMesh);

    // Floating chrome torus rings
    const ringMat = new THREE.MeshStandardMaterial({
        color: 0xf1ff66,
        metalness: 0.85,
        roughness: 0.2,
        emissive: 0x222600,
    });
    const ring1 = new THREE.Mesh(new THREE.TorusGeometry(2.55, 0.018, 12, 110), ringMat);
    ring1.rotation.x = Math.PI / 2.5;
    ring1.rotation.y = 0.35;
    heroGroup.add(ring1);

    const ring2Mat = new THREE.MeshStandardMaterial({
        color: 0xfe531d,
        metalness: 0.8,
        roughness: 0.25,
    });
    const ring2 = new THREE.Mesh(new THREE.TorusGeometry(3.0, 0.012, 10, 110), ring2Mat);
    ring2.rotation.x = -Math.PI / 3.2;
    ring2.rotation.z = 0.4;
    heroGroup.add(ring2);

    // Orbiting metallic spheres
    const satGeom = new THREE.SphereGeometry(0.11, 20, 20);
    const sat1 = new THREE.Mesh(satGeom, new THREE.MeshStandardMaterial({ color: 0xf1ff66, metalness: 0.9, roughness: 0.1 }));
    sat1.position.set(2.55, 0, 0);
    ring1.add(sat1);

    const sat2 = new THREE.Mesh(satGeom, new THREE.MeshStandardMaterial({ color: 0xfe531d, metalness: 0.9, roughness: 0.1 }));
    sat2.position.set(-3.0, 0, 0);
    ring2.add(sat2);

    // Subtle floating dust particles (lightweight 140 points)
    const pCount = 140;
    const pPos = new Float32Array(pCount * 3);
    for (let i = 0; i < pCount; i++) {
        pPos[i * 3] = (Math.random() - 0.5) * 14;
        pPos[i * 3 + 1] = (Math.random() - 0.5) * 9;
        pPos[i * 3 + 2] = (Math.random() - 0.5) * 8 - 1;
    }
    const pGeom = new THREE.BufferGeometry();
    pGeom.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
    const pMat = new THREE.PointsMaterial({ color: 0xf1ff66, size: 0.035, transparent: true, opacity: 0.55 });
    const dust = new THREE.Points(pGeom, pMat);
    scene.add(dust);

    // Responsive offset so the 3D star sits cleanly on the right/center without blocking headline
    function updateLayout() {
        if (window.innerWidth >= 992) {
            heroGroup.position.set(1.85, 0, 0);
            heroGroup.scale.setScalar(1.0);
        } else {
            heroGroup.position.set(0, -0.35, -0.6);
            heroGroup.scale.setScalar(0.76);
        }
    }
    updateLayout();

    // Mouse parallax across the whole hero section
    const pointer = { x: 0, y: 0, tx: 0, ty: 0 };
    window.addEventListener('pointermove', (e) => {
        pointer.tx = (e.clientX / window.innerWidth) * 2 - 1;
        pointer.ty = -(e.clientY / window.innerHeight) * 2 + 1;
    }, { passive: true });

    // Scroll depth reaction inside hero
    let scrollYNorm = 0;
    window.addEventListener('scroll', () => {
        scrollYNorm = Math.min(1, window.scrollY / Math.max(1, window.innerHeight));
    }, { passive: true });

    // Auto-pause WebGL loop when scrolled past hero
    let isVisible = true;
    if ('IntersectionObserver' in window) {
        const obs = new IntersectionObserver((entries) => {
            isVisible = entries[0].isIntersecting;
        }, { threshold: 0.02 });
        obs.observe(canvas);
    }

    window.addEventListener('resize', () => {
        size = getSize();
        camera.aspect = size.w / size.h;
        camera.updateProjectionMatrix();
        renderer.setSize(size.w, size.h, false);
        updateLayout();
    });

    const clock = new THREE.Clock();
    function animate() {
        requestAnimationFrame(animate);
        if (!isVisible) return;

        const t = clock.getElapsedTime();
        pointer.x += (pointer.tx - pointer.x) * 0.07;
        pointer.y += (pointer.ty - pointer.y) * 0.07;

        if (!prefersReduced) {
            starMesh.rotation.y = t * 0.38 + pointer.x * 0.55 + scrollYNorm * 1.4;
            starMesh.rotation.x = Math.sin(t * 0.5) * 0.14 - pointer.y * 0.38 + scrollYNorm * 0.5;
            starMesh.position.y = Math.sin(t * 1.05) * 0.12 - scrollYNorm * 0.6;

            ring1.rotation.z = t * 0.25 + scrollYNorm * 1.2;
            ring2.rotation.y = -t * 0.18 - scrollYNorm * 0.9;

            dust.rotation.y = t * 0.03 + pointer.x * 0.05;
            camera.position.x = pointer.x * 0.22;
            camera.position.y = pointer.y * 0.15;
            camera.lookAt(0, 0, 0);
        }

        renderer.render(scene, camera);
    }

    animate();
})();
