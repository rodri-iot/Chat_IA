# Claims RAG – Gemini

Sistema de **chat inteligente para reembolsos de seguros** basado en **RAG (Retrieval-Augmented Generation)**.  
El objetivo es asistir a usuarios respondiendo dudas sobre el proceso de reembolsos, límites de cobertura y vigencias de pólizas, utilizando **modelos Gemini (gratis en AI Studio)** y un almacén vectorial local (**ChromaDB**).

---

## 1. Objetivo del proyecto
- Ingerir documentos de pólizas de seguros (en formato Markdown o texto).  
- Permitir consultas en lenguaje natural sobre coberturas, topes y plazos.  
- Retornar respuestas **con citas** para asegurar **grounding** y trazabilidad.  
- Minimizar costos usando:
  - **Embeddings de Gemini (models/text-embedding-004)**.  
  - **Generación con Gemini 2.5 Flash-Lite**.  
  - **Rerank opcional con BM25** (sin GPU/Torch).  

---

## 2. Setup

Crea un entorno virtual e instala dependencias:
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edita `.env`:

```
GOOGLE_API_KEY=tu_api_key
GENAI_MODEL=models/gemini-2.5-flash
RERANK=on
TOP_K=6
```

## 3. Ingesta de documentos

Coloca tus pólizas en `data/policies/*.md`.

Luego corre:

```bash
make ingest
```

## Ejecutar API

Levanta el servidor:

```bash
make run
```

**Endpoints principales**

- Health check:

```bash
GET http://localhost:8000/health
→ {"ok": true}
```

- Chat (RAG QA):

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"¿Cuál es el tope de odontología y plazo de presentación?"}]}'
```

Ejemplo de respuesta:

```json
{
  "answer": "El tope de odontología es de 300 USD por año calendario. El plazo máximo de presentación es de 90 días.",
  "citations": [
    {"source":"sample_policy.md","chunk_id":"sample_policy.md::c000","score":0.91,"text":"..."}
  ],
  "no_answer": false,
  "followups": [],
  "safety_flags": []
}
```

- Extracción estructurada (JSON-mode):

```bash
curl -X POST http://localhost:8000/chat/extract \
  -H "Content-Type: application/json" \
  -d '{"text":"Proveedor: Clínica Dental Sonrisa\nFecha: 2025-08-21\nMoneda: USD\nMonto: 120.00\nPóliza: ABC-123"}'
```

## 5. Mejoras implementadas

- Score seguro:
    Se cambió la fórmula de `score = 1 - d` → `score = 1 / (1 + d)` para evitar valores negativos.
    Esto asegura interpretabilidad (0–1).
- Rerank opcional (RERANK=on):
    Integra BM25 sobre los chunks recuperados.
    Combina `0.6 * cosine_score + 0.4 * bm25_norm` para mejorar precisión en consultas con términos exactos.
- Grounding gate:
    Si `avg(top3_score)` < umbral → devuelve `no_answer=true` y sugiere follow-ups.
    Previene hallucinations.
- Schema validation con Pydantic:
    El extractor valida facturas con campos tipados (`provider`, `service_date`, `amount`, etc.).

## 6. Limitaciones actuales

- Context window: limitado por la capacidad del modelo Gemini elegido.
- Datos no estructurados: OCR/parseo adicional requerido para PDFs o imágenes.
- Corpus pequeño: el ejemplo usa 1 póliza; con más docs, el rerank se vuelve crítico.
- Privacidad: en modo Cloud, la información viaja a la API de Google.
- Opción: usar embeddings locales y/o LLM on-premise para máxima privacidad.

## 7. Próximos pasos

- Añadir más documentos y versiones de pólizas para testear RERANK.
- Agregar métricas automáticas (Hit@k, RAGAS).
- Integrar un frontend simple (chat UI).
- Opcional: soportar archivos (PDF, imágenes) con OCR.

## 8. Autor

Rodrigo Jurgen Pinedo Nava

Data Scientist & BI Consultant

- GitHub: rodri-iot
- Email: rodrigo.j.pinedo@gmail.com
- LinkedIn: [Rodrigo Pinedo](https://www.linkedin.com/in/rodrigopinedo/)