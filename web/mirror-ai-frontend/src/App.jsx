import Home from "./pages/Home";
import { AuthUserProvider } from "./context/AuthUserContext";


export default function App() {

  return (
    <AuthUserProvider>
      <Home/>
    </AuthUserProvider>
  );
}
