import { useMemo, useState } from "react";
import { useConversationTimelineContext } from "../../../context/ConversationTimelineContext";
import AnalysisSidebar from "./AnalysisSidebar";
import { useParticipants } from "@livekit/components-react";
import { ENDPOINTS } from "../../../config";
import { useAnalysisTrigger } from "../../../utils/useAnalysisTrigger";

export default function CallAnalysisPanel({ roomName }) {
  const { speechEvents, bodySegments } = useConversationTimelineContext();
  const participants = useParticipants();
  const [analysisState, setAnalysisState] = useState({
    loading: false,
    error: null,
    data: null,
  });

  // identity = kombinacija emailova svih ucesnika, menja se kada se soba promeni
  const identity = useMemo(() => {
    const emails = [
      ...new Set(participants.map((p) => p.identity || p.name).filter(Boolean)),
    ];

    if (emails.length === 0) return roomName || "no_participants";

    return `${emails.sort().join("__")}`;
  }, [participants, roomName]);

  useAnalysisTrigger({
    speechEvents,
    bodySegments,
    onAnalysisReady: async ({ speechChunk, bodyChunk, reason }) => {
      try {
        setAnalysisState({ loading: true, error: null, data: null });

        const turns = speechChunk.map((block) => ({
          speaker: block.speaker,
          speech: block.text,
          body_language: JSON.stringify(bodyChunk[block.speaker] || {}),
        }));

        await fetch(ENDPOINTS.INGEST, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            session_id: identity,
            turns,
          }),
        });

        // 2) Povuci agregiranu analizu za celu sesiju
        const res = await fetch(ENDPOINTS.ANALYZE, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ session_id: identity, limit: 3 }),
        });

        if (!res.ok) {
          throw new Error(`Analyze failed: ${res.status}`);
        }

        const payload = await res.json();

        // payload shape (backend novi):
        // {
        //   session_id,
        //   episodes_used,
        //   current_state: {...},
        //   trend: {...},
        //   qualitative_shift: {...},
        //   overall_direction
        // }

        setAnalysisState({
          loading: false,
          error: null,
          data: {
            reason,
            speechChunk,
            bodyChunk,
            analysis: payload,
          },
        });
      } catch (err) {
        console.error("Analysis error", err);
        setAnalysisState({
          loading: false,
          error: err?.message || "Greška pri analizi",
          data: null,
        });
      }
    },
  });

  // const [state, setState] = useState({
  //   loading: false,
  //   error: null,
  //   data: {
  //     reason: "test-trigger",
  //     analysis: {
  //       session_id: "test-session-002",
  //       episodes_used: 2,
  //       current_state: {
  //         emotion: "anxious-stressed",
  //         energy: 0.55,
  //         openness: 0.4,
  //         stress: 0.75,
  //         wants: [
  //           "reassurance",
  //           "work-life balance",
  //           "recognition",
  //           "support",
  //           "clarity",
  //           "relief",
  //         ],
  //         thinks: [
  //           "I am overwhelmed with work.",
  //           "I need a break.",
  //           "Am I doing enough?",
  //           "I can't keep up this pace.",
  //           "I need help.",
  //         ],
  //         feels: [
  //           "anxious",
  //           "stressed",
  //           "frustrated",
  //           "overwhelmed",
  //           "exhausted",
  //         ],
  //         hides: [
  //           "vulnerability",
  //           "dissatisfaction",
  //           "fear of failure",
  //           "insecurity about performance",
  //           "need for help",
  //         ],
  //         plans: [
  //           "seek feedback",
  //           "manage time better",
  //           "reach out for support",
  //           "set boundaries",
  //           "prioritize tasks",
  //         ],
  //         host_direction: [
  //           "stress management",
  //           "work-life balance",
  //           "seeking support",
  //           "recognizing achievements",
  //         ],
  //       },
  //       trend: {
  //         energy: {
  //           start: 0.55,
  //           end: 0.55,
  //           direction: "stable",
  //           change: 0,
  //         },
  //         stress: {
  //           start: 0.8,
  //           end: 0.75,
  //           direction: "stable",
  //           change: -0.05,
  //         },
  //         openness: {
  //           start: 0.45,
  //           end: 0.4,
  //           direction: "stable",
  //           change: -0.05,
  //         },
  //       },
  //       qualitative_shift: {
  //         new_feels: ["exhausted", "stressed"],
  //         resolved_feels: [],
  //         persistent_feels: ["anxious", "frustrated", "overwhelmed"],
  //         new_wants: [
  //           "clarity",
  //           "reassurance",
  //           "recognition",
  //           "relief",
  //           "support",
  //           "work-life balance",
  //         ],
  //       },
  //       overall_direction: "mixed",
  //     },
  //   },
  // });

  return <AnalysisSidebar state={analysisState} />;
}
