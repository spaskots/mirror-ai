import {
  FilesetResolver,
  FaceLandmarker,
  PoseLandmarker,
  HandLandmarker,
} from "@mediapipe/tasks-vision";

import { FACE_ALLOWED } from "./points/face_points";
import { POSE_ALLOWED } from "./points/pose_points";
import { HAND_ALLOWED } from "./points/hand_points";
import { faceVectorFromLandmarks, poseVectorFromLandmarks, handVectorFromLandmarks } from "../../../utils/normVectors";

// L2 prag (send-only-on-change)
function changedEnough(prev, curr, eps = 1e-3) {
  if (!prev || !curr || prev.length !== curr.length) return true;
  let acc = 0;
  for (let i = 0; i < curr.length; i++) {
    const d = curr[i] - prev[i];
    acc += d * d;
    if (acc > eps) return true;
  }
  return false;
}

const MAX_DPR = 1.5;
const FACE_EVERY = 1;
const POSE_EVERY = 2;
const HAND_EVERY = 2;

export class DetectionEngine {
  constructor() {
    this.faceLandmarker = null;
    this.poseLandmarker = null;
    this.handLandmarker = null;
    
    this.frameCount = 0;
    this.lastDims = { w: 0, h: 0, dpr: 1 };
    
    this.allowedFace = new Set(FACE_ALLOWED);
    this.allowedPose = new Set(POSE_ALLOWED);
    this.allowedHand = new Set(HAND_ALLOWED);
    
    // Previous vectors for change detection
    this.prevFace = null;
    this.prevPose = null;
    this.prevLeftHand = null;
    this.prevRightHand = null;
  }

  async initialize() {
    const vision = await FilesetResolver.forVisionTasks(
      "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@latest/wasm"
    );

    this.faceLandmarker = await FaceLandmarker.createFromOptions(vision, {
      baseOptions: {
        modelAssetPath: "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task",
      },
      runningMode: "VIDEO",
      outputFaceBlendshapes: false,
      numFaces: 1,
    });

    this.poseLandmarker = await PoseLandmarker.createFromOptions(vision, {
      baseOptions: {
        modelAssetPath: "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/latest/pose_landmarker_lite.task",
      },
      runningMode: "VIDEO",
      numPoses: 1,
    });

    this.handLandmarker = await HandLandmarker.createFromOptions(vision, {
      baseOptions: {
        modelAssetPath: "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task",
      },
      runningMode: "VIDEO",
      numHands: 2,
    });
  }

  calculateDimensions(videoElement) {
    const rawDpr = window.devicePixelRatio || 1;
    const dpr = Math.min(rawDpr, MAX_DPR);
    const targetW = Math.round(videoElement.videoWidth * dpr);
    const targetH = Math.round(videoElement.videoHeight * dpr);
    
    const dimensionsChanged = 
      this.lastDims.w !== targetW || 
      this.lastDims.h !== targetH || 
      this.lastDims.dpr !== dpr;
    
    if (dimensionsChanged) {
      this.lastDims = { w: targetW, h: targetH, dpr };
    }
    
    return { ...this.lastDims, dimensionsChanged };
  }

  detectAll(videoElement) {
    this.frameCount++;
    const t = performance.now();
    const { dpr, dimensionsChanged } = this.calculateDimensions(videoElement);

    let faceResult = null;
    let poseResult = null;
    let handsResult = null;

    // Face detection (every frame)
    if (this.frameCount % FACE_EVERY === 0) {
      faceResult = this.detectFace(videoElement, t, dpr);
    }

    // Pose detection (every other frame)
    if (this.frameCount % POSE_EVERY === 0) {
      poseResult = this.detectPose(videoElement, t, dpr);
    }

    // Hands detection (every other frame)
    if (this.frameCount % HAND_EVERY === 0) {
      handsResult = this.detectHands(videoElement, t, dpr);
    }

    return {
      face: faceResult,
      pose: poseResult,
      hands: handsResult,
      dpr,
      dimensionsChanged,
      hasChanges: this.checkForChanges(faceResult, poseResult, handsResult)
    };
  }

  detectFace(videoElement, timestamp, dpr) {
    const res = this.faceLandmarker.detectForVideo(videoElement, timestamp);
    if (!res?.faceLandmarks?.length) return null;

    const landmarks = res.faceLandmarks[0];
    const scaledLandmarks = landmarks.map(p => ({
      x: p.x * videoElement.videoWidth * dpr,
      y: p.y * videoElement.videoHeight * dpr,
    }));

    const vector = faceVectorFromLandmarks(scaledLandmarks);
    const changed = changedEnough(this.prevFace, vector);

    return {
      landmarks: scaledLandmarks,
      vector,
      originalLandmarks: landmarks,
      allowedPoints: this.allowedFace,
      changed
    };
  }

  detectPose(videoElement, timestamp, dpr) {
    const res = this.poseLandmarker.detectForVideo(videoElement, timestamp);
    if (!res?.landmarks?.length) return null;

    const landmarks = res.landmarks[0];
    const scaledLandmarks = landmarks.map(p => ({
      x: p.x * videoElement.videoWidth * dpr,
      y: p.y * videoElement.videoHeight * dpr,
    }));

    const vector = poseVectorFromLandmarks(scaledLandmarks);
    const changed = changedEnough(this.prevPose, vector);

    return {
      landmarks: scaledLandmarks,
      vector,
      originalLandmarks: landmarks,
      allowedPoints: this.allowedPose,
      changed
    };
  }

  detectHands(videoElement, timestamp, dpr) {
    const res = this.handLandmarker.detectForVideo(videoElement, timestamp);
    if (!res?.landmarks?.length) return null;

    const hands = res.landmarks.map((landmarks, index) => {
      const scaledLandmarks = landmarks.map(p => ({
        x: p.x * videoElement.videoWidth * dpr,
        y: p.y * videoElement.videoHeight * dpr,
      }));

      const handedness = res.handednesses?.[index]?.[0]?.categoryName || "";
      const vector = handVectorFromLandmarks(scaledLandmarks);
      
      return {
        landmarks: scaledLandmarks,
        vector,
        originalLandmarks: landmarks,
        handedness: handedness.toLowerCase(),
        allowedPoints: this.allowedHand
      };
    });

    const leftHand = hands.find(h => h.handedness.includes('left'));
    const rightHand = hands.find(h => h.handedness.includes('right'));

    const leftChanged = leftHand ? changedEnough(this.prevLeftHand, leftHand.vector) : false;
    const rightChanged = rightHand ? changedEnough(this.prevRightHand, rightHand.vector) : false;

    return {
      left: leftHand ? { ...leftHand, changed: leftChanged } : null,
      right: rightHand ? { ...rightHand, changed: rightChanged } : null,
      all: hands
    };
  }

  checkForChanges(faceResult, poseResult, handsResult) {
    return (
      (faceResult?.changed) ||
      (poseResult?.changed) ||
      (handsResult?.left?.changed) ||
      (handsResult?.right?.changed)
    );
  }

  updatePreviousVectors(results) {
    if (results.face?.changed) {
      this.prevFace = results.face.vector;
    }
    if (results.pose?.changed) {
      this.prevPose = results.pose.vector;
    }
    if (results.hands?.left?.changed) {
      this.prevLeftHand = results.hands.left.vector;
    }
    if (results.hands?.right?.changed) {
      this.prevRightHand = results.hands.right.vector;
    }
  }

  cleanup() {
    this.faceLandmarker?.close();
    this.poseLandmarker?.close();
    this.handLandmarker?.close();
  }
}