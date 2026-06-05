// RemotePoseOverlay.jsx
import { useEffect, useRef } from "react";
import { DetectionEngine } from "./detection/DetectionEngine";
import { DetectionRenderer } from "./detection/DetectionRenderer";
import { DataSender } from "./detection/DataSender";
import { computeGaze } from "./detection/gaze";
import { useConversationTimelineContext } from "../../context/ConversationTimelineContext";
import { ENDPOINTS } from "../../config";


// const SERVER_URL = "http://localhost:8000/classify";
const SERVER_URL = ENDPOINTS.CLASSIFY_WS;

export default function RemotePoseOverlay({ remoteVideoTrack, subject }) {
  const { updateBodySegments } = useConversationTimelineContext();
  const videoEl = useRef(null);
  const overlayEl = useRef(null);
  const detectionEngineRef = useRef(null);
  const dataSenderRef = useRef(null);
  const rafRef = useRef(null);

  useEffect(() => {
    let trackAttached = false;
    let running = true;

    async function initialize() {
      detectionEngineRef.current = new DetectionEngine();
      await detectionEngineRef.current.initialize();

      dataSenderRef.current = new DataSender(SERVER_URL, {
        subject,
        onSegmentsUpdate: ({ subject, segments }) => {
          // upis u context
          updateBodySegments(subject, segments);
        },
      });

      startDetectionLoop();
    }

    function attachTrack() {
      if (!remoteVideoTrack || !videoEl.current || trackAttached) return;
      remoteVideoTrack.attach(videoEl.current);
      trackAttached = true;
    }

    function startDetectionLoop() {
      const renderer = new DetectionRenderer(overlayEl.current);

      const loop = () => {
        if (!running) return;

        const v = videoEl.current;
        if (!v || !v.videoWidth || !detectionEngineRef.current) {
          rafRef.current = requestAnimationFrame(loop);
          return;
        }

        // update canvas dimenzija
        renderer.updateDimensions(v);

        // detekcija (face/pose/hands)
        const results = detectionEngineRef.current.detectAll(v);

        // crtanje skeletona / lica
        renderer.render(results);

        // pogled (gaze)
        let gaze = null;
        if (results.face?.landmarks?.length) {
          gaze = computeGaze(
            results.face.landmarks,
          );
        }
        if (gaze) {
          // nacrtaj strelicu pogleda
          renderer.renderGaze(gaze);

          // >>> gaze kanal u DataSender-u: koristi direktno gaze.text
          const gazeLabel = gaze.text; // npr. "Looking Left"
          if (dataSenderRef.current) {
            dataSenderRef.current.updateGazeLabel(gazeLabel);
          }
        } else {
          // nema detekcije pogleda → po želji zatvori trenutni gaze segment
          if (dataSenderRef.current) {
            dataSenderRef.current.updateGazeLabel(null);
          }
        }

        // slanje vektora na backend (Deep model koji vraća label-e)
        dataSenderRef.current.send(results);

        // sledeći frame
        if ("requestVideoFrameCallback" in v) {
          v.requestVideoFrameCallback(() => {
            if (running) rafRef.current = requestAnimationFrame(loop);
          });
        } else {
          rafRef.current = requestAnimationFrame(loop);
        }
      };

      rafRef.current = requestAnimationFrame(loop);
    }

    attachTrack();
    initialize();

    return () => {
      running = false;

      if (remoteVideoTrack && videoEl.current) {
        remoteVideoTrack.detach(videoEl.current);
      }
      if (rafRef.current) cancelAnimationFrame(rafRef.current);

      detectionEngineRef.current?.cleanup();

      // zatvori sve segmente do trenutka gašenja
      try {
        dataSenderRef.current?.finalizeAll();
      } catch {}

      // opcionalno zatvori WS
      try {
        dataSenderRef.current?.ws?.close();
      } catch {}
    };
  }, [remoteVideoTrack, subject]);

  return (
    <div style={{ position: "relative", width: "100%", maxWidth: 400 }}>
      <video
        ref={videoEl}
        autoPlay
        playsInline
        muted
        style={{
          width: "100%",
          height: "auto",
          display: "block",
          objectFit: "contain",
          borderRadius: 8,
        }}
      />
      <canvas
        ref={overlayEl}
        style={{ position: "absolute", inset: 0, pointerEvents: "none" }}
      />
    </div>
  );
}
