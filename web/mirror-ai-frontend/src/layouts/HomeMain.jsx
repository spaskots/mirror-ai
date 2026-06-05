// src/pages/HomeMain.jsx
import { useState, useEffect } from "react";
import styled from "styled-components";

import { useAuthUser } from "../context/AuthUserContext";
import Header from "./Header"; // ako ga držiš negde drugde, prilagodi putanju
import AuthScreen from "../components/AuthScreen";
import CallPage from "../components/call/CallPage";
import LeftMeetingScreen from "../components/LeftMeetingScreen"; // tvoja zasebna komponenta za "left meeting" ekran

export default function HomeMain() {
  const { auth, logoutUser } = useAuthUser();

  const [activeRoom, setActiveRoom] = useState(null); // null = home, string = soba
  const [joinCode, setJoinCode] = useState("");
  const [lastRoom, setLastRoom] = useState(null);
  const [leftMeeting, setLeftMeeting] = useState(false);
  const [countdown, setCountdown] = useState(30);

  const generateRoomName = () => {
    if (typeof window !== "undefined" && window.crypto?.randomUUID) {
      return window.crypto.randomUUID().slice(0, 8);
    }
    return Math.random().toString(36).substring(2, 10);
  };

  const handleNewMeeting = () => {
    const roomName = generateRoomName();
    setActiveRoom(roomName);
    setLastRoom(roomName);
    setLeftMeeting(false);
  };

  const handleJoin = () => {
    const trimmed = joinCode.trim();
    if (!trimmed) return;
    setActiveRoom(trimmed);
    setLastRoom(trimmed);
    setLeftMeeting(false);
  };

  const handleLeave = (roomName) => {
    // poziva se iz CallPage preko onLeave
    setActiveRoom(null);
    setLastRoom(roomName || lastRoom);
    setLeftMeeting(true);
    setCountdown(30);
  };

  const handleLogout = () => {
    setActiveRoom(null);
    setJoinCode("");
    setLastRoom(null);
    setLeftMeeting(false);
    logoutUser();
  };

  // auto povratak sa LeftMeetingScreen posle 30s
  useEffect(() => {
    if (!leftMeeting) return;

    setCountdown(30);
    const intervalId = setInterval(() => {
      setCountdown((prev) => {
        if (prev <= 1) {
          clearInterval(intervalId);
          setLeftMeeting(false);
          return 0;
        }
        return prev - 1;
      });
    }, 1000);

    return () => clearInterval(intervalId);
  }, [leftMeeting]);

  const inCall = Boolean(activeRoom);

  // ako nema auth → samo login/register ekran
  if (!auth) {
    return <AuthScreen />;
  }

  return (
    <Wrapper>
      {!inCall && <Header auth={auth} onLogout={handleLogout} />}

      <Main>
        {inCall ? (
          // U pozivu
          <CallContainer>
            <CallPage roomName={activeRoom} onLeave={handleLeave} />
          </CallContainer>
        ) : leftMeeting ? (
          // Ekran kada izađeš iz sobe (zasebna komponenta)
          <LeftMeetingScreen
            lastRoom={lastRoom}
            countdown={countdown}
            onRejoin={() => {
              if (!lastRoom) return;
              setActiveRoom(lastRoom);
              setLeftMeeting(false);
            }}
            onReturnHome={() => {
              setLeftMeeting(false);
            }}
          />
        ) : (
          // Home + landing u istoj komponenti (kao što si tražio)
          <HomeSection>
            <HeroText>
              <Title>Video calls and meetings for everyone</Title>
              <Subtitle>
                Connect, collaborate and reflect with Mirror Call before or
                after your real conversations.
              </Subtitle>
            </HeroText>

            <ControlsRow>
              <PrimaryButton onClick={handleNewMeeting}>
                New meeting
              </PrimaryButton>

              <JoinBox>
                <JoinInput
                  value={joinCode}
                  onChange={(e) => setJoinCode(e.target.value)}
                  placeholder="Enter a code or link"
                />
                <JoinButton
                  type="button"
                  onClick={handleJoin}
                  disabled={!joinCode.trim()}
                >
                  Join
                </JoinButton>
              </JoinBox>
            </ControlsRow>

            <Divider />

            <InfoBlock>
              <InfoTitle>Get a link that you can share</InfoTitle>
              <InfoText>
                Click <strong>New meeting</strong> to create a room you can join
                now or later and share with someone else.
              </InfoText>
            </InfoBlock>
          </HomeSection>
        )}
      </Main>
    </Wrapper>
  );
}

//
// STYLES
//

const Wrapper = styled.div`
  min-height: 100vh;
  background: rgba(0, 0, 0, 0.87);
  color: #fff;
  font-family: Inter, system-ui, sans-serif;
  display: flex;
  flex-direction: column;
`;

const Main = styled.main`
  flex: 1;
  padding: 24px 16px 16px;
  display: flex;
  justify-content: center;
  overflow-y: scroll;
`;

const HomeSection = styled.section`
  width: 100%;
  max-width: 800px;
  text-align: center;
`;

const HeroText = styled.div`
  margin-bottom: 32px;
`;

const Title = styled.h1`
  font-size: 32px;
  font-weight: 600;
  margin-bottom: 12px;
`;

const Subtitle = styled.p`
  font-size: 16px;
  color: #e5e7eb;
  max-width: 520px;
  margin: 0 auto;
`;

const ControlsRow = styled.div`
  display: flex;
  justify-content: center;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 32px;
`;

const PrimaryButton = styled.button`
  padding: 10px 18px;
  border-radius: 999px;
  border: none;
  background: #2563eb;
  color: #fff;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: 0.15s ease-in-out;
  min-width: 130px;

  &:hover {
    background: #1d4ed8;
  }
`;

const JoinBox = styled.div`
  display: flex;
  align-items: center;
  border-radius: 999px;
  border: 1px solid #4b5563;
  background: #020617;
  overflow: hidden;
  min-width: 260px;
`;

const JoinInput = styled.input`
  flex: 1;
  padding: 8px 12px;
  border: none;
  background: transparent;
  color: #fff;
  font-size: 14px;

  &:focus {
    outline: none;
  }

  &::placeholder {
    color: #6b7280;
  }
`;

const JoinButton = styled.button`
  padding: 8px 12px;
  border: none;
  background: transparent;
  color: ${(p) => (p.disabled ? "#6b7280" : "#60a5fa")};
  font-size: 14px;
  font-weight: 500;
  cursor: ${(p) => (p.disabled ? "default" : "pointer")};
  transition: 0.15s ease-in-out;

  &:hover {
    background: ${(p) =>
      p.disabled ? "transparent" : "rgba(96, 165, 250, 0.1)"};
  }
`;

const Divider = styled.hr`
  margin: 40px auto 28px;
  max-width: 640px;
  border: none;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
`;

const InfoBlock = styled.div`
  max-width: 480px;
  margin: 0 auto;
`;

const InfoTitle = styled.h2`
  font-size: 18px;
  font-weight: 500;
  margin-bottom: 8px;
`;

const InfoText = styled.p`
  font-size: 14px;
  color: #d1d5db;
`;

const CallContainer = styled.div`
  width: 100%;
  border-radius: 16px;
  overflow: hidden;
  border: 1px solid rgba(255, 255, 255, 0.08);
  background: #020617;
  display: flex;
  flex-direction: column;
  min-height: calc(100vh - 96px); /* desktop visina */

  /* 📱 MOBILNI prikaz */
  @media (max-width: 768px) {
    min-height: auto;
    //height: 100vh; /* fullscreen */
    border-radius: 0; /* bez zaobljenja */
    border: none; /* nema okvira */
    margin: 0;
    padding: 0;
    flex: 1;
  }
`;
