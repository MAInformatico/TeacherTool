
const API_URL = "/api";

export interface Student {
  id: string;
  Name: string;
  Reading: string;
  Listening: string;
  Writing: string;
  Speaking: string;
  Use_English: string;
}

export interface ReportRequest {
  num_exam: number;
  language_level: "B1" | "B2" | "C1";
  students: number;
  dict_list_values: {
    Name: string[];
    Reading: string[];
    Listening: string[];
    Writing: string[];
    Speaking: string[];
    Use_English: string[];
  };
}

export async function generateReport(
  payload: ReportRequest
): Promise<Blob> {
  const response = await fetch(`${API_URL}/get_files`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify(payload)
  });

  if (!response.ok) {
    let message = `Error HTTP ${response.status}`;

    try {
      const error = await response.json();
      message = error.detail || message;
    } catch {
      // La respuesta no contiene JSON.
    }

    throw new Error(message);
  }

  return response.blob();
}
