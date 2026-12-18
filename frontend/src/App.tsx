
import { useState } from "react";
import {
  GraduationCap, LayoutDashboard, FileText,
  Settings, Plus, Trash2, Download,
  Users, LoaderCircle, AlertCircle
} from "lucide-react";

import {
  generateReport,
  type Student,
  type ReportRequest
} from "./services/api";

import "./styles.css";

const emptyStudent = (): Student => ({
  id: crypto.randomUUID(),
  Name: "",
  Reading: "",
  Listening: "",
  Writing: "",
  Speaking: "",
  Use_English: ""
});

const fields = [
  { key: "Reading", label: "Reading" },
  { key: "Use_English", label: "Use of English" },
  { key: "Writing", label: "Writing" },
  { key: "Listening", label: "Listening" },
  { key: "Speaking", label: "Speaking" }
] as const;

export default function App() {
  const [level, setLevel] = useState<"B1" | "B2" | "C1">("B2");
  const [students, setStudents] = useState<Student[]>([
    emptyStudent()
  ]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const activeFields = fields.filter(
    field => level !== "B1" || field.key !== "Use_English"
  );

  function updateStudent(
    id: string,
    field: keyof Student,
    value: string
  ) {
    setStudents(current =>
      current.map(student =>
        student.id === id
          ? { ...student, [field]: value }
          : student
      )
    );
  }

  function addStudent() {
    setStudents(current => [...current, emptyStudent()]);
  }

  function removeStudent(id: string) {
    setStudents(current =>
      current.length > 1
        ? current.filter(student => student.id !== id)
        : current
    );
  }

  async function handleGenerate() {
    setError("");
    setSuccess("");

    if (students.some(student => !student.Name.trim())) {
      setError("Todos los alumnos deben tener un nombre.");
      return;
    }

    const scorePattern = /^\d+(\.\d+)?\/\d+(\.\d+)?$/;

    for (const student of students) {
      for (const field of activeFields) {
        const value = student[field.key];

        if (!value.trim()) {
          continue;
        }

        if (!scorePattern.test(value)) {
          setError(
            `Revisa ${field.label} de ${student.Name}. ` +
            "Utiliza el formato 35/40."
          );
          return;
        }

        const [obtained, maximum] = value.split("/").map(Number);

        if (maximum <= 0 || obtained > maximum) {
          setError(
            `La puntuación de ${field.label} de ` +
            `${student.Name} no es válida.`
          );
          return;
        }
      }
    }

    const payload: ReportRequest = {
      num_exam: 1,
      language_level: level,
      students: students.length,
      dict_list_values: {
        Name: students.map(s => s.Name.trim()),
        Reading: students.map(s => s.Reading),
        Listening: students.map(s => s.Listening),
        Writing: students.map(s => s.Writing),
        Speaking: students.map(s => s.Speaking),
        Use_English: students.map(s =>
          level === "B1" ? "X" : s.Use_English
        )
      }
    };

    setLoading(true);

    try {
      const blob = await generateReport(payload);
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");

      link.href = url;
      link.download = "test_results.docx";
      document.body.appendChild(link);
      link.click();
      link.remove();

      URL.revokeObjectURL(url);
      setSuccess("Informe generado correctamente.");
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "No se pudo generar el informe."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <GraduationCap size={24} />
          </div>
          <div>
            <strong>TeacherTool</strong>
            <small>Academic management</small>
          </div>
        </div>

        <div className="nav-label">MENÚ PRINCIPAL</div>

        <div className="nav-item active">
          <LayoutDashboard size={19} />
          Panel principal
        </div>

        <div className="nav-item">
          <Users size={19} />
          Evaluación de alumnos
        </div>

        <div className="nav-item">
          <FileText size={19} />
          Informes
        </div>

        <div className="nav-item">
          <Settings size={19} />
          Configuración
        </div>

        <div className="sidebar-footer">
          TeacherTool · v1.0.0
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <span>TeacherTool / Panel principal</span>
          <span className="status">
            <span className="status-dot" />
            Aplicación disponible
          </span>
        </header>

        <div className="content">
          <div className="page-heading">
            <div>
              <h1>Evaluación de alumnos</h1>
              <p>
                Introduce las calificaciones y genera
                automáticamente los informes.
              </p>
            </div>
          </div>

          <section className="stats">
            <div className="stat-card">
              <Users className="stat-icon blue" />
              <div>
                <span>Alumnos introducidos</span>
                <strong>{students.length}</strong>
              </div>
            </div>

            <div className="stat-card">
              <FileText className="stat-icon green" />
              <div>
                <span>Nivel seleccionado</span>
                <strong>{level}</strong>
              </div>
            </div>
          </section>

          <section className="panel">
            <div className="panel-heading">
              <div>
                <h2>Configuración del examen</h2>
                <p>Selecciona el nivel de idioma.</p>
              </div>
            </div>

            <div className="config-grid">
              <label>
                Nivel de idioma
                <select
                  value={level}
                  onChange={e =>
                    setLevel(e.target.value as "B1" | "B2" | "C1")
                  }
                >
                  <option value="B1">B1</option>
                  <option value="B2">B2</option>
                  <option value="C1">C1</option>
                </select>
              </label>

              <label>
                Número de examen
                <input value="1" disabled />
                <small>
                  La versión actual del generador trabaja con
                  un examen por petición.
                </small>
              </label>
            </div>
          </section>

          <section className="panel">
            <div className="panel-heading students-heading">
              <div>
                <h2>Calificaciones</h2>
                <p>
                  Introduce las notas en formato obtenido/máximo.
                  Ejemplo: 35/40.
                  {level === "B1" && " Use of English no se evalúa en B1."}
                </p>
              </div>

              <button className="secondary-button" onClick={addStudent}>
                <Plus size={17} />
                Añadir alumno
              </button>
            </div>

            <div className="table-wrapper">
              <table>
                <thead>
                  <tr>
                    <th>Alumno</th>
                    {activeFields.map(field => (
                      <th key={field.key}>{field.label}</th>
                    ))}
                    <th></th>
                  </tr>
                </thead>

                <tbody>
                  {students.map((student, index) => (
                    <tr key={student.id}>
                      <td>
                        <input
                          className="name-input"
                          placeholder={`Alumno ${index + 1}`}
                          value={student.Name}
                          onChange={e =>
                            updateStudent(
                              student.id,
                              "Name",
                              e.target.value
                            )
                          }
                        />
                      </td>

                      {activeFields.map(field => (
                        <td key={field.key}>
                          <input
                            className="score-input"
                            placeholder="35/40"
                            value={student[field.key]}
                            onChange={e =>
                              updateStudent(
                                student.id,
                                field.key,
                                e.target.value
                              )
                            }
                          />
                        </td>
                      ))}

                      <td>
                        <button
                          className="icon-button"
                          title="Eliminar alumno"
                          onClick={() => removeStudent(student.id)}
                        >
                          <Trash2 size={17} />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="table-footer">
              {students.length} alumnos
            </div>

            {error && (
              <div className="message error">
                <AlertCircle size={18} />
                {error}
              </div>
            )}

            {success && (
              <div className="message success">
                <Download size={18} />
                {success}
              </div>
            )}

            <div className="actions">
              <button
                className="primary-button"
                onClick={handleGenerate}
                disabled={loading}
              >
                {loading
                  ? <LoaderCircle className="spin" size={19} />
                  : <Download size={19} />}
                {loading
                  ? "Generando informe..."
                  : "Generar informe DOCX"}
              </button>
            </div>
          </section>

          <footer>
            TeacherTool · Gestión de evaluaciones académicas
          </footer>
        </div>
      </main>
    </div>
  );
}
