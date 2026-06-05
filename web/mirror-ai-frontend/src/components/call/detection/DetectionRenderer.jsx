export class DetectionRenderer {
  constructor(canvasElement) {
    this.canvas = canvasElement;
    this.ctx = canvasElement?.getContext('2d');
    this.colors = {
      face: 'rgba(0, 180, 255, 0.9)',
      pose: 'rgba(0, 255, 120, 0.9)',
      hand: 'rgba(255, 180, 0, 0.9)',
      gaze: 'rgba(255, 0, 0, 0.95)',
      text: '#00FF00'
    };
    this.sizes = {
      face: 4.2,
      pose: 4.6,
      hand: 4.8,
      gaze: 3.0 
    };
  }

  updateDimensions(videoElement) {
    if (!this.canvas || !videoElement) return;

    const dpr = window.devicePixelRatio || 1;
    const cappedDpr = Math.min(dpr, 1.5);
    const targetW = Math.round(videoElement.videoWidth * cappedDpr);
    const targetH = Math.round(videoElement.videoHeight * cappedDpr);

    if (this.canvas.width !== targetW || this.canvas.height !== targetH) {
      this.canvas.width = targetW;
      this.canvas.height = targetH;
      
      // CSS dimenzije prilagodi video renderu
      this.canvas.style.width = videoElement.clientWidth + "px";
      this.canvas.style.height = videoElement.clientHeight + "px";
    }
  }

  render(results) {
    if (!this.ctx || !this.canvas) return;

    // Clear canvas
    this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);

    // Render each detection type
    if (results.face) {
      this.renderPoints(results.face.landmarks, results.face.allowedPoints, this.colors.face, this.sizes.face, results.dpr);
    }

    if (results.pose) {
      this.renderPoints(results.pose.landmarks, results.pose.allowedPoints, this.colors.pose, this.sizes.pose, results.dpr);
    }

    if (results.hands) {
      if (results.hands.left) {
        this.renderPoints(results.hands.left.landmarks, results.hands.left.allowedPoints, this.colors.hand, this.sizes.hand, results.dpr);
      }
      if (results.hands.right) {
        this.renderPoints(results.hands.right.landmarks, results.hands.right.allowedPoints, this.colors.hand, this.sizes.hand, results.dpr);
      }
    }
  }

  renderPoints(landmarks, allowedPoints, color, baseSize, dpr) {
    if (!landmarks?.length || !allowedPoints) return;

    const size = baseSize * dpr;

    this.ctx.fillStyle = color;
    this.ctx.beginPath();

    for (let i = 0; i < landmarks.length; i++) {
      if (!allowedPoints.has(i)) continue;
      
      const point = landmarks[i];
      this.ctx.moveTo(point.x + size, point.y);
      this.ctx.arc(point.x, point.y, size, 0, Math.PI * 2);
    }

    this.ctx.fill();
  }

  renderGaze(gaze) {
  if (!gaze || !this.ctx) return;
  const { p1, p2, xDeg, yDeg, zDeg } = gaze;

  // Strelica nosa (ostaje)
  this.ctx.strokeStyle = this.colors.gaze;
  this.ctx.lineWidth = 3;
  this.ctx.beginPath();
  this.ctx.moveTo(p1.x, p1.y);
  this.ctx.lineTo(p2.x, p2.y);
  this.ctx.stroke();

  // Mali vrh strelice (ostaje)
  const ang = Math.atan2(p2.y - p1.y, p2.x - p1.x);
  const head = 10;
  this.ctx.beginPath();
  this.ctx.moveTo(p2.x, p2.y);
  this.ctx.lineTo(p2.x - head * Math.cos(ang - Math.PI / 6), p2.y - head * Math.sin(ang - Math.PI / 6));
  this.ctx.lineTo(p2.x - head * Math.cos(ang + Math.PI / 6), p2.y - head * Math.sin(ang + Math.PI / 6));
  this.ctx.closePath();
  this.ctx.fillStyle = this.colors.gaze;
  this.ctx.fill();

  // **NEMA canvas teksta**
  // samo jedna linija u konzolu:
  //console.log(`${gaze.text} ${xDeg.toFixed(2)} ${yDeg.toFixed(2)} ${zDeg.toFixed(2)}`);
}

}