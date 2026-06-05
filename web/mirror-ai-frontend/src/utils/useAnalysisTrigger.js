import { useEffect, useRef } from "react";

/**
 * speechEvents: [{ timeStart, timeEnd, speaker, text }]
 * bodySegments: {
 *   [subject]: {
 *     face: [{ label, start, end }...],
 *     pose: [...],
 *     leftHand: [...],
 *     rightHand: [...],
 *     gaze: [...]
 *   }
 * }
 *
 * onAnalysisReady({ speechChunk, bodyChunk, reason })
 */
export function useAnalysisTrigger({
  speechEvents,
  bodySegments,
  onAnalysisReady,
  paddingMs = 900,
}) {
  // koji speech index smo poslednji obradili
  const lastProcessedIdxRef = useRef(0);

  /** ============================================================
   * SPOJI SVE SPEECH EVENTE ISTOG GOVORNIKA U BLOKOVE
   * ============================================================ */
  function mergeSpeechBySpeaker(speechEvents, fromIdx, toIdx) {
    if (fromIdx > toIdx) return [];

    const slice = speechEvents.slice(fromIdx, toIdx + 1);
    if (!slice.length) return [];

    const merged = [];
    let current = { ...slice[0] };

    for (let i = 1; i < slice.length; i++) {
      const next = slice[i];

      if (next.speaker === current.speaker) {
        // produži blok
        current.timeEnd = next.timeEnd;
        current.text = `${current.text} ${next.text}`.trim();
      } else {
        // zatvori blok
        merged.push(current);
        current = { ...next };
      }
    }

    merged.push(current);
    return merged;
  }

  /** ============================================================
   * SPOJI BODY SEGMENTE (samo susedni isti label)
   * ============================================================ */
  function mergeSegments(segs) {
    if (!segs || segs.length === 0) return [];

    const merged = [];
    let current = { ...segs[0] };

    for (let i = 1; i < segs.length; i++) {
      const next = segs[i];

      if (next.label === current.label) {
        // spajanje
        current.end = Math.max(
          current.end ?? current.start,
          next.end ?? next.start
        );
      } else {
        merged.push(current);
        current = { ...next };
      }
    }

    merged.push(current);
    return merged;
  }

  /** ============================================================
   * Izvuci body chunk u prozoru
   * ============================================================ */
  function buildBodyChunk(winStart, winEnd) {
    const result = {};
    const windowStart = winStart - paddingMs;
    const windowEnd = winEnd ;

    for (const [subject, chans] of Object.entries(bodySegments || {})) {
      const subjObj = {
        face: [],
        pose: [],
        leftHand: [],
        rightHand: [],
        gaze: [],
      };

      for (const channel of Object.keys(subjObj)) {
        const segs = chans?.[channel] || [];

        const filtered = segs
          .filter((seg) => seg.start != null && seg.end != null)
          .filter((seg) => seg.end >= windowStart && seg.start <= windowEnd)
          .map((seg) => ({
            label: seg.label,
            start: Math.max(seg.start, windowStart),
            end: Math.min(seg.end, windowEnd),
          }));

        const compressed = mergeSegments(filtered);

        if (compressed.length) {
          subjObj[channel] = compressed;
        }
      }

      if (
        subjObj.face.length ||
        subjObj.pose.length ||
        subjObj.leftHand.length ||
        subjObj.rightHand.length ||
        subjObj.gaze.length
      ) {
        result[subject] = subjObj;
      }
    }

    return result;
  }

  /** ============================================================
   * GLAVNA LOGIKA (trigger kada imaš 2 pitanja)
   * ============================================================ */
  useEffect(() => {
    if (!speechEvents.length) return;

    const lastIdx = speechEvents.length - 1;
    const rawEvent = speechEvents[lastIdx];
    if (!rawEvent) return;

    if (lastIdx < lastProcessedIdxRef.current) return;

    const fromIdx = lastProcessedIdxRef.current;

    // spoji govor
    const speechChunk = mergeSpeechBySpeaker(speechEvents, fromIdx, lastIdx);
    if (!speechChunk.length) return;

    // spoji tekst svih blokova
    const combinedText = speechChunk.map((b) => b.text).join(" ");
    const questionCount = combinedText.split("?").length - 1;

    // uslov: barem dva upitnika → tema zatvorena
    if (questionCount < 2) return;

    // TEMP PROZOR
    const tStart = speechChunk[0].timeStart;
    const tEnd = speechChunk[speechChunk.length - 1].timeEnd;

    const bodyChunk = buildBodyChunk(tStart, tEnd);

    // pomeri pointer
    lastProcessedIdxRef.current = lastIdx + 1;

    // callback
    onAnalysisReady?.({
      speechChunk,
      bodyChunk,
      reason: "two-questions-trigger",
    });
  }, [speechEvents, bodySegments, onAnalysisReady, paddingMs]);
}
