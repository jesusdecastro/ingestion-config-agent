import { Route, Routes } from 'react-router-dom';
import { Layout } from './components/layouts/Layout';
import { EditorPage } from './pages/EditorPage';
import { ProjectsPage } from './pages/ProjectsPage';
import { SetupPage } from './pages/SetupPage';
import { TemplatesPage } from './pages/TemplatesPage';
import { WelcomePage } from './pages/WelcomePage';
import { KnowledgeBasePage } from './pages/KnowledgeBasePage';

function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<WelcomePage />} />
        <Route path="/setup" element={<SetupPage />} />
        <Route path="/projects" element={<ProjectsPage />} />
        <Route path="/templates" element={<TemplatesPage />} />
        <Route path="/knowledge" element={<KnowledgeBasePage />} />
        <Route path="/editor/:id?" element={<EditorPage />} />
      </Routes>
    </Layout>
  );
}

export default App;
