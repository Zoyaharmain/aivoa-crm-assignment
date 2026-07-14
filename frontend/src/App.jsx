import "./App.css";
import Header from "./components/layout/Header";
import InteractionForm from "./components/form/InteractionForm";
import ChatAssistant from "./components/chat/ChatAssistant";

function App() {
  return (
    <div className="app">
      <Header />

      <main className="dashboard">

        <section className="leftSection">
          <InteractionForm />
        </section>

        <aside className="rightSection">
          <ChatAssistant />
        </aside>

      </main>
    </div>
  );
}

export default App;