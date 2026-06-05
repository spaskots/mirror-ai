// StyledAnalysisSidebar.jsx
import React from "react";
import styled, { keyframes } from "styled-components";

function levelLabel(v) {
  if (v == null) return "N/A";
  if (v < 0.33) return "Low";
  if (v < 0.66) return "Medium";
  return "High";
}

function levelBar(v) {
  if (v == null) return 0;
  return Math.max(0, Math.min(100, Math.round(v * 100)));
}

function directionIcon(dir) {
  if (!dir) return "–";
  if (dir === "up") return "↑";
  if (dir === "down") return "↓";
  return "→";
}

function directionColor(dir) {
  if (!dir) return "#94a3b8"; // neutral
  if (dir === "up") return "#22c55e"; // emerald
  if (dir === "down") return "#fb7185"; // rose
  return "#94a3b8";
}

function badgeForDirection(overall) {
  if (overall === "improving")
    return {
      label: "IMPROVING",
      bg: "rgba(34,197,94,0.12)",
      color: "#4ade80",
      border: "rgba(34,197,94,0.35)",
      icon: "🟢",
    };
  if (overall === "worsening")
    return {
      label: "WORSENING",
      bg: "rgba(248,113,113,0.12)",
      color: "#fb7185",
      border: "rgba(248,113,113,0.35)",
      icon: "🔴",
    };
  if (overall === "mixed")
    return {
      label: "MIXED",
      bg: "rgba(234,179,8,0.12)",
      color: "#facc15",
      border: "rgba(234,179,8,0.35)",
      icon: "🟡",
    };
  return {
    label: "NEUTRAL",
    bg: "rgba(148,163,184,0.10)",
    color: "#e5e7eb",
    border: "rgba(51,65,85,1)",
    icon: "⚪",
  };
}

// ---- styled components ----

const Sidebar = styled.aside`
  width: 100%;
  //max-width: 380px;
  border-left: 1px solid rgba(15, 23, 42, 0.9);
  background: radial-gradient(
    circle at top,
    #020617 0%,
    #020617 40%,
    #020617 100%
  );
  color: #e5e7eb;
  display: flex;
  flex-direction: column;
  backdrop-filter: blur(18px);
  max-height: 80vh;
`;

const Header = styled.div`
  padding: 14px 16px;
  border-bottom: 1px solid rgba(15, 23, 42, 0.9);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  overflow-y: scroll;
`;

const HeaderTitle = styled.h2`
  font-size: 10px;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  color: #cbd5f5;
  font-weight: 600;
`;

const HeaderSub = styled.p`
  margin-top: 4px;
  font-size: 11px;
  color: #64748b;
`;

const Badge = styled.div`
  padding: 4px 8px;
  border-radius: 999px;
  font-size: 10px;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  gap: 4px;
  border: 1px solid ${(p) => p.border};
  background: ${(p) => p.bg};
  color: ${(p) => p.color};
`;

const Content = styled.div`
  flex: 1;
  padding: 14px 16px 16px;
  display: flex;
  flex-direction: column;
  gap: 14px;
  overflow-y: auto;
`;

const Section = styled.section`
  display: flex;
  flex-direction: column;
  gap: 6px;
`;

const SectionTitle = styled.h3`
  font-size: 10px;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: #94a3b8;
  font-weight: 600;
`;

const MetricGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
`;

const MetricCard = styled.div`
  border-radius: 16px;
  background: radial-gradient(
    circle at top left,
    #020617,
    #020617 45%,
    #020617 100%
  );
  border: 1px solid rgba(15, 23, 42, 0.95);
  padding: 10px;
  box-shadow: 0 0 0 1px rgba(15, 23, 42, 0.9);
  display: flex;
  flex-direction: column;
  gap: 6px;
`;

const MetricHeader = styled.div`
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
`;

const MetricLabel = styled.div`
  display: flex;
  align-items: center;
  gap: 6px;
  span.label {
    font-size: 12px;
    font-weight: 500;
    color: #e5e7eb;
  }
`;

const MetricLevel = styled.span`
  font-size: 10px;
  color: #9ca3af;
`;

const MetricBarBg = styled.div`
  margin-top: 2px;
  height: 6px;
  border-radius: 999px;
  background: #020617;
  overflow: hidden;
`;

const MetricBarFill = styled.div`
  height: 100%;
  border-radius: 999px;
  background: linear-gradient(90deg, #22c55e, #38bdf8, #6366f1);
  width: ${(p) => p.width}%;
  transition: width 0.3s ease-out;
`;

const MetricScale = styled.div`
  display: flex;
  justify-content: space-between;
  font-size: 10px;
  color: #64748b;
`;

const TrendCard = styled.div`
  border-radius: 16px;
  background: radial-gradient(
    circle at top left,
    #020617,
    #020617 50%,
    #020617 100%
  );
  border: 1px solid rgba(15, 23, 42, 0.95);
  padding: 10px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 11px;
`;

const TrendRow = styled.div`
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  color: #cbd5f5;
`;

const TrendLeft = styled.div`
  display: flex;
  align-items: center;
  gap: 8px;
  span.name {
    width: 60px;
    text-transform: capitalize;
    color: #e5e7eb;
    font-size: 11px;
  }
  span.values {
    color: #64748b;
    font-size: 11px;
  }
`;

const TrendRight = styled.div`
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 11px;
`;

const TrendChange = styled.span`
  font-size: 10px;
  color: #9ca3af;
`;

const PillsRow = styled.div`
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
`;

const Pill = styled.span`
  padding: 2px 8px;
  border-radius: 999px;
  border: 1px solid ${(p) => p.border};
  background: ${(p) => p.bg};
  color: ${(p) => p.color};
  font-size: 10px;
`;

const LineHeader = styled.div`
  display: flex;
  align-items: center;
  gap: 4px;
  color: #94a3b8;
  font-size: 11px;
  font-weight: 500;
`;

const ListLabel = styled.div`
  font-size: 11px;
  font-weight: 600;
  color: #e5e7eb;
  margin-bottom: 2px;
`;

const ListEmpty = styled.div`
  font-size: 11px;
  color: #6b7280;
`;

const ListUl = styled.ul`
  padding-left: 16px;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
  li {
    font-size: 11px;
    color: #e5e7eb;
  }
`;

const EmptyStateWrapper = styled(Sidebar)`
  align-items: stretch;
`;

const EmptyInner = styled.div`
  padding: 14px 16px;
  border-bottom: 1px solid rgba(15, 23, 42, 0.9);
`;

const EmptyBody = styled.div`
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 16px;
  text-align: center;
  font-size: 12px;
  color: #6b7280;
`;

const shimmer = keyframes`
  0% { background-position: -200px 0; }
  100% { background-position: 200px 0; }
`;

const LoadingSidebar = styled(Sidebar)`
  & .shimmer {
    background: linear-gradient(
      90deg,
      rgba(15, 23, 42, 0.9) 0%,
      rgba(30, 64, 175, 0.7) 50%,
      rgba(15, 23, 42, 0.9) 100%
    );
    background-size: 400px 100%;
    animation: ${shimmer} 1.2s infinite;
  }
`;

const LoadingBlock = styled.div`
  height: ${(p) => p.h || 80}px;
  border-radius: 18px;
  margin-bottom: 10px;
`;

const CenterError = styled.div`
  flex: 1;
  padding: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  flex-direction: column;
  gap: 4px;
  font-size: 12px;
`;

// ---- helper subcomponents ----

function LinePills({ label, items, color, icon }) {
  const list = Array.isArray(items) ? items : [];
  let bg, txt, border;
  if (label === "New") {
    bg = "rgba(34,197,94,0.10)";
    txt = "#bbf7d0";
    border = "rgba(34,197,94,0.35)";
  } else if (label === "Resolved") {
    bg = "rgba(56,189,248,0.10)";
    txt = "#e0f2fe";
    border = "rgba(56,189,248,0.35)";
  } else {
    bg = "rgba(234,179,8,0.10)";
    txt = "#fef3c7";
    border = "rgba(234,179,8,0.35)";
  }

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
      <LineHeader>
        <span>{icon}</span>
        <span>{label}:</span>
      </LineHeader>
      {list.length === 0 ? (
        <ListEmpty>None detected.</ListEmpty>
      ) : (
        <PillsRow>
          {list.map((item) => (
            <Pill key={item} bg={bg} color={txt} border={border}>
              {item}
            </Pill>
          ))}
        </PillsRow>
      )}
    </div>
  );
}

function ListBlock({ label, items }) {
  const list = Array.isArray(items) ? items : [];
  return (
    <div>
      <ListLabel>{label}:</ListLabel>
      {list.length === 0 ? (
        <ListEmpty>Nema jasno detektovanih.</ListEmpty>
      ) : (
        <ListUl>
          {list.map((item, idx) => (
            <li key={idx}>{item}</li>
          ))}
        </ListUl>
      )}
    </div>
  );
}

// ---- main component ----

export default function AnalysisSidebar({ state }) {
  const { loading, error, data } = state || {};
  const analysis = data?.analysis;

  // Empty state
  if (!loading && !error && !analysis) {
    return (
      <EmptyStateWrapper>
        <EmptyInner>
          <HeaderTitle>Session insights</HeaderTitle>
          <HeaderSub>
            Sistem će ovde prikazati psihološki rezime čim se skupi dovoljno
            signala iz razgovora.
          </HeaderSub>
        </EmptyInner>
        <EmptyBody>
          Još nema analize za ovu sesiju.
          <br />
          Kada se zatvori jedna tema, analiza će se automatski pojaviti ovde.
        </EmptyBody>
      </EmptyStateWrapper>
    );
  }

  // Loading state
  if (loading) {
    return (
      <LoadingSidebar>
        <Header>
          <div>
            <HeaderTitle>Session insights</HeaderTitle>
            <HeaderSub>Analiza u toku…</HeaderSub>
          </div>
        </Header>
        <Content>
          <LoadingBlock className="shimmer" h={80} />
          <LoadingBlock className="shimmer" h={80} />
          <LoadingBlock className="shimmer" h={96} />
        </Content>
      </LoadingSidebar>
    );
  }

  // Error state
  if (error) {
    return (
      <Sidebar>
        <Header>
          <HeaderTitle>Session insights</HeaderTitle>
        </Header>
        <CenterError>
          <div style={{ color: "#fb7185", fontWeight: 500, fontSize: 13 }}>
            Greška pri analizi
          </div>
          <div style={{ color: "#9ca3af", fontSize: 11 }}>{error}</div>
        </CenterError>
      </Sidebar>
    );
  }

  const current = analysis?.current_state || {};
  const trend = analysis?.trend || {};
  const shift = analysis?.qualitative_shift || {};
  const overall = analysis?.overall_direction;
  const episodesUsed = analysis?.episodes_used;
  const badge = badgeForDirection(overall);
  const lastTriggerReason = data?.reason;

  const metrics = [
    {
      key: "emotion",
      label: "Emotion",
      icon: "😶",
      type: "emotion",
      value: current.emotion || "unknown",
    },
    {
      key: "energy",
      label: "Energy",
      icon: "⚡",
      type: "numeric",
      value: current.energy,
      trend: trend.energy,
    },
    {
      key: "stress",
      label: "Stress",
      icon: "🔥",
      type: "numeric",
      value: current.stress,
      trend: trend.stress,
    },
    {
      key: "openness",
      label: "Openness",
      icon: "🗣️",
      type: "numeric",
      value: current.openness,
      trend: trend.openness,
    },
  ];

  return (
    <Sidebar>
      <Header>
        <div>
          <HeaderTitle>Session analysis</HeaderTitle>
          {episodesUsed != null && (
            <HeaderSub>
              Bazirano na{" "}
              <span style={{ fontWeight: 500, color: "#e5e7eb" }}>
                {episodesUsed}
              </span>{" "}
              epizod
              {episodesUsed === 1 ? "i" : episodesUsed < 5 ? "e" : "a"}.
              {lastTriggerReason && (
                <>
                  <br />
                  Trigger:{" "}
                  <span style={{ color: "#e5e7eb" }}>{lastTriggerReason}</span>
                </>
              )}
            </HeaderSub>
          )}
        </div>
        <Badge bg={badge.bg} color={badge.color} border={badge.border}>
          <span>{badge.icon}</span>
          <span>{badge.label}</span>
        </Badge>
      </Header>

      <Content>
        {/* CURRENT STATE */}
        <Section>
          <SectionTitle>Current state</SectionTitle>
          <MetricGrid>
            {metrics.map((m) => (
              <MetricCard key={m.key}>
                <MetricHeader>
                  <MetricLabel>
                    <span>{m.icon}</span>
                    <span className="label">{m.label}</span>
                  </MetricLabel>
                  {m.type === "numeric" && (
                    <MetricLevel>{levelLabel(m.value)}</MetricLevel>
                  )}
                </MetricHeader>
                {m.type === "emotion" ? (
                  <div
                    style={{
                      marginTop: 4,
                      fontSize: 13,
                      fontWeight: 600,
                      color: "#f9fafb",
                    }}
                  >
                    {m.value}
                  </div>
                ) : (
                  <>
                    <MetricBarBg>
                      <MetricBarFill width={levelBar(m.value)} />
                    </MetricBarBg>
                    <MetricScale>
                      <span>0</span>
                      <span>{m.value != null ? m.value.toFixed(2) : "–"}</span>
                      <span>1</span>
                    </MetricScale>
                  </>
                )}
              </MetricCard>
            ))}
          </MetricGrid>
        </Section>

        {/* TREND */}
        <Section>
          <SectionTitle>Trend (start → now)</SectionTitle>
          <TrendCard>
            {["energy", "stress", "openness"].map((key) => {
              const t = trend[key] || {};
              return (
                <TrendRow key={key}>
                  <TrendLeft>
                    <span className="name">{key}</span>
                    <span className="values">
                      {t.start != null ? t.start.toFixed(2) : "–"} →{" "}
                      {t.end != null ? t.end.toFixed(2) : "–"}
                    </span>
                  </TrendLeft>
                  <TrendRight>
                    <span
                      style={{
                        fontSize: 12,
                        fontWeight: 600,
                        color: directionColor(t.direction),
                      }}
                    >
                      {directionIcon(t.direction)}
                    </span>
                    {t.change != null && (
                      <TrendChange>
                        {t.change > 0 ? "+" : ""}
                        {t.change.toFixed(2)}
                      </TrendChange>
                    )}
                  </TrendRight>
                </TrendRow>
              );
            })}
          </TrendCard>
        </Section>

        {/* EMOTIONAL SHIFT */}
        <Section>
          <SectionTitle>Emotional change</SectionTitle>
          <TrendCard style={{ gap: 8 }}>
            <LinePills label="New" color="" items={shift.new_feels} icon="🟢" />
            <LinePills
              label="Resolved"
              color=""
              items={shift.resolved_feels}
              icon="🔵"
            />
            <LinePills
              label="Persistent"
              color=""
              items={shift.persistent_feels}
              icon="🟡"
            />
          </TrendCard>
        </Section>

        {/* PSYCHOLOGICAL SIGNALS */}
        <Section>
          <SectionTitle>Psychological signals</SectionTitle>
          <TrendCard style={{ gap: 8 }}>
            <ListBlock label="Wants" items={current.wants} />
            <ListBlock label="Thinks" items={current.thinks} />
            <ListBlock label="Feels" items={current.feels} />
          </TrendCard>
          <TrendCard style={{ gap: 8 }}>
            <ListBlock label="Hides" items={current.hides} />
            <ListBlock label="Plans" items={current.plans} />
          </TrendCard>
        </Section>
      </Content>
    </Sidebar>
  );
}
