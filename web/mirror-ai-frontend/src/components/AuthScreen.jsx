// src/components/AuthScreen.jsx
import { useState } from "react";
import styled from "styled-components";
import { useAuthUser } from "../context/AuthUserContext";

export default function AuthScreen() {
  const { loginUser, registerUser } = useAuthUser();

  const [mode, setMode] = useState("login"); // "login" | "register"
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      if (mode === "register") {
        await registerUser(email, password);
      } else {
        await loginUser(email, password);
      }
    } catch (err) {
      setError(err.message || "Greška");
    } finally {
      setLoading(false);
    }
  }

  return (
    <Wrapper>
      <Card>
        <Title>{mode === "login" ? "Prijava" : "Registracija"}</Title>
        <Subtitle>Uloguj se ili napravi nalog da bi pristupio sobi.</Subtitle>

        <Form onSubmit={handleSubmit}>
          <Input
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="Email"
          />

          <Input
            type="password"
            required
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Lozinka"
          />

          {error && <ErrorText>{error}</ErrorText>}

          <SubmitButton type="submit" disabled={loading}>
            {loading
              ? "Radim..."
              : mode === "login"
              ? "Prijavi se"
              : "Registruj se"}
          </SubmitButton>
        </Form>

        <SwitchRow>
          {mode === "login" ? (
            <>
              Nemaš nalog?{" "}
              <SwitchButton type="button" onClick={() => setMode("register")}>
                Registruj se
              </SwitchButton>
            </>
          ) : (
            <>
              Već imaš nalog?{" "}
              <SwitchButton type="button" onClick={() => setMode("login")}>
                Prijavi se
              </SwitchButton>
            </>
          )}
        </SwitchRow>
      </Card>
    </Wrapper>
  );
}

/* STYLES */

const Wrapper = styled.div`
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #050712;
  color: #fff;
  padding: 16px;
  font-family: Inter, system-ui, sans-serif;
`;

const Card = styled.div`
  width: 100%;
  max-width: 380px;
  background: #111827;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 18px 40px rgba(0, 0, 0, 0.6);
`;

const Title = styled.h2`
  margin-bottom: 8px;
  font-size: 22px;
  font-weight: 600;
`;

const Subtitle = styled.p`
  font-size: 13px;
  opacity: 0.7;
  margin-bottom: 16px;
`;

const Form = styled.form`
  display: flex;
  flex-direction: column;
  gap: 12px;
`;

const Input = styled.input`
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid #374151;
  background: #020617;
  color: #fff;
  font-size: 14px;

  &:focus {
    outline: none;
    border-color: #2563eb;
  }

  &::placeholder {
    color: #6b7280;
  }
`;

const ErrorText = styled.div`
  color: #f97373;
  font-size: 13px;
`;

const SubmitButton = styled.button`
  margin-top: 8px;
  padding: 10px 12px;
  border-radius: 10px;
  border: none;
  background: #2563eb;
  color: #fff;
  font-size: 14px;
  font-weight: 500;
  cursor: ${(p) => (p.disabled ? "default" : "pointer")};
  opacity: ${(p) => (p.disabled ? 0.7 : 1)};
  transition: background 0.15s ease-in-out, opacity 0.15s ease-in-out;

  &:hover {
    background: ${(p) => (p.disabled ? "#2563eb" : "#1d4ed8")};
  }
`;

const SwitchRow = styled.div`
  margin-top: 16px;
  font-size: 13px;
`;

const SwitchButton = styled.button`
  border: none;
  background: transparent;
  color: #60a5fa;
  cursor: pointer;
  padding: 0;
  margin-left: 4px;

  &:hover {
    text-decoration: underline;
  }
`;
