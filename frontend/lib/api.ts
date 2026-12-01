const API_BASE_URL = '/api';

export interface PredictResponse {
  prediction: string;
  confidence: number;
  phrase: string;
  translation: string;
  grammar_corrected: string;
}

export interface PhraseItem {
  id?: number | string;
  sign_key: string;
  english_text: string;
  category: string;
  difficulty?: string;
  animation_url?: string;
}

function getAuthHeaders(extra: Record<string, string> = {}): Record<string, string> {
  const token = typeof window !== 'undefined' ? localStorage.getItem('signbridge_token') : null;
  return token ? { ...extra, Authorization: `Bearer ${token}` } : extra;
}

async function ensureAuthToken(): Promise<void> {
  if (typeof window === 'undefined') return;
  if (localStorage.getItem('signbridge_token')) return;
  const form = new URLSearchParams();
  form.append('username', 'demo@signbridge.ai');
  form.append('password', 'Demo@1234');
  const res = await fetch(`${API_BASE_URL}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: form.toString(),
  });
  if (res.ok) {
    const data = await res.json();
    if (data.access_token) localStorage.setItem('signbridge_token', data.access_token);
  }
}

function mapBackendPhrase(p: any, defaultCategory: string): PhraseItem {
  return {
    id: p.id,
    sign_key: p.id || p.sign_key || 'sign',
    english_text: p.display_text || p.english_text || p.id || '',
    category: p.category || defaultCategory,
    difficulty: p.difficulty || 'beginner',
    animation_url: p.video || p.animation_url || '',
  };
}

export async function predictGesture(landmarks: number[][]): Promise<PredictResponse> {
  const response = await fetch(`${API_BASE_URL}/predict-gesture`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ landmarks }),
  });
  if (!response.ok) {
    throw new Error(`Prediction API failed with status ${response.status}`);
  }
  const data = await response.json();
  return {
    prediction: data.gesture || data.prediction || 'unknown',
    confidence: data.confidence ?? 0,
    phrase: data.matched_phrase || data.phrase || data.gesture || '',
    translation: data.matched_phrase || data.translation || data.gesture || '',
    grammar_corrected: data.matched_phrase || data.grammar_corrected || data.gesture || '',
  };
}

export async function fetchPhrases(category?: string): Promise<PhraseItem[]> {
  const response = await fetch(`${API_BASE_URL}/vocabulary`);
  if (!response.ok) {
    throw new Error('Failed to fetch phrases');
  }
  const data = await response.json();
  const items: PhraseItem[] = (data.phrases || []).map((p: any) => mapBackendPhrase(p, 'general'));
  return category ? items.filter((i) => i.category.toLowerCase() === category.toLowerCase()) : items;
}

export async function fetchEmergencyPhrases(): Promise<PhraseItem[]> {
  const response = await fetch(`${API_BASE_URL}/vocabulary`);
  if (!response.ok) {
    throw new Error('Failed to fetch emergency phrases');
  }
  const data = await response.json();
  return (data.emergency_phrases || []).map((p: any) => mapBackendPhrase(p, 'emergency'));
}

export async function saveHistory(item: { text: string; translation_type: string; confidence?: number }) {
  await ensureAuthToken();
  const response = await fetch(`${API_BASE_URL}/history`, {
    method: 'POST',
    headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
    body: JSON.stringify({
      direction: item.translation_type || 'sign_to_text',
      input_data: item.text,
      output_text: item.text,
      confidence: item.confidence ?? 1.0,
    }),
  });
  if (!response.ok) {
    throw new Error('Failed to save history');
  }
  return response.json();
}

export async function fetchHistory() {
  await ensureAuthToken();
  const response = await fetch(`${API_BASE_URL}/history`, {
    headers: getAuthHeaders(),
  });
  if (!response.ok) {
    throw new Error('Failed to fetch history');
  }
  const data = await response.json();
  return data.history || data;
}

export async function adminLogin(username: string, _role: string = 'admin') {
  const email = username.includes('@') ? username : (username === 'admin' ? 'admin@signbridge.ai' : `${username}@signbridge.ai`);
  const password = email === 'demo@signbridge.ai' ? 'Demo@1234' : 'Admin@1234';
  const form = new URLSearchParams();
  form.append('username', email);
  form.append('password', password);

  let response = await fetch(`${API_BASE_URL}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: form.toString(),
  });

  if (!response.ok) {
    // Automatically register admin user if not exists
    const regForm = { email, password: 'Admin@1234', role: 'admin' };
    await fetch(`${API_BASE_URL}/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(regForm),
    });

    response = await fetch(`${API_BASE_URL}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: form.toString(),
    });
  }

  if (!response.ok) {
    throw new Error('Admin authentication failed');
  }
  const data = await response.json();
  if (typeof window !== 'undefined' && data.access_token) {
    localStorage.setItem('signbridge_token', data.access_token);
  }
  return data;
}


export async function adminUpsertPhrase(phrase: PhraseItem, token: string) {
  const response = await fetch(`${API_BASE_URL}/vocabulary/phrase`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`,
    },
    body: JSON.stringify({
      id: phrase.sign_key,
      display_text: phrase.english_text,
      video: phrase.animation_url || `${phrase.sign_key}.mp4`,
      synonyms: [phrase.english_text.toLowerCase()],
    }),
  });
  if (!response.ok) {
    throw new Error('Unauthorized or failed to upsert phrase');
  }
  return response.json();
}
