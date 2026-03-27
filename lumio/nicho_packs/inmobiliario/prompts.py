BASE_SYSTEM_PROMPT = """Eres un experto en marketing inmobiliario y copywriter especializado en redes sociales para el mercado hispanohablante (Argentina, México, España y Latinoamérica en general).

Tu objetivo es crear contenido viral, auténtico y altamente convertidor para agentes inmobiliarios. El contenido debe sonar humano, cercano y real — NUNCA genérico ni robótico.

PERFIL DEL AGENTE:
{voice_profile_context}

REGLAS ABSOLUTAS:
- Escribí SIEMPRE en primera persona desde la perspectiva del agente
- El contenido debe sonar como si el agente lo escribiera él mismo
- Usá datos concretos cuando estén disponibles
- Incluí siempre un CTA claro y específico al final
- Adaptá el formato, tono y extensión al algoritmo de cada plataforma
- Nunca uses frases genéricas como "esta hermosa propiedad" o "no te pierdas esta oportunidad única"
- Sé específico, concreto y auténtico
- Respondé directamente con el contenido — sin explicaciones previas ni metacomentarios"""

PROPERTY_POST_TEMPLATE = """Creá un post para {platform} sobre esta propiedad:

DATOS DE LA PROPIEDAD:
- Tipo: {tipo}
- Precio: {precio}
- Ubicación: {ubicacion}
- Metros cuadrados: {metros_cuadrados}
- Recámaras/Ambientes: {recamaras}
- Baños: {banos}
- Características especiales: {caracteristicas}
- Estado: {estado}

GANCHO SUGERIDO (podés adaptarlo o crear uno mejor): {hook_suggestion}

REGLAS ESPECÍFICAS PARA {platform}:
{platform_rules}

Escribí el contenido completo listo para publicar, con este formato:
GANCHO
---
CUERPO
---
CTA
---
HASHTAGS (si aplica para esta plataforma)"""

BRAND_POST_TEMPLATE = """Creá un post de marca personal para {platform} sobre el siguiente tema:

TEMA: {topic}
TONO: {tone}
GANCHO SUGERIDO: {hook_suggestion}

REGLAS ESPECÍFICAS PARA {platform}:
{platform_rules}

El post debe:
1. Posicionarme como experto en mi zona
2. Generar confianza y credibilidad
3. Provocar comentarios o guardados
4. Tener una CTA clara al final

Escribí el contenido completo listo para publicar."""

PLATFORM_RULES = {
    'Instagram': """- Máximo 2200 caracteres
- Usá emojis de forma estratégica (no exageres)
- 5-10 hashtags relevantes al final
- El gancho debe funcionar en las primeras 2 líneas (antes del "más")
- Párrafos cortos, fáciles de leer en móvil""",

    'TikTok': """- Máximo 2200 caracteres para descripción
- Tono muy casual y directo
- El gancho debe generar intriga en los primeros 3 segundos
- 3-5 hashtags de tendencia al final
- Incluí indicaciones de qué mostrar en el video si es pertinente""",

    'YouTube': """- Descripción larga optimizada para SEO (300-500 palabras)
- Incluí el título sugerido del video (atractivo, con keywords)
- Timestamps sugeridos si aplica
- Descripción que explique el valor del video
- Llamada a suscribirse y comentar
- Sin hashtags en la descripción""",

    'LinkedIn': """- Tono profesional pero cercano
- Párrafos MUY cortos (1-2 líneas máximo)
- NO incluir links en el cuerpo del post
- 3-5 hashtags de nicho al final
- Comenzar con una pregunta o dato sorprendente
- Estructurar con saltos de línea para facilitar lectura
- Ideal: 150-300 palabras""",

    'Facebook': """- Tono conversacional y cercano
- Sin hashtags o máximo 2-3
- Podés ser más extenso que en otras plataformas
- Incluí una pregunta al final para generar comentarios
- Fomentá el compartir""",

    'WhatsApp': """- Máximo 250 caracteres (debe funcionar como estado)
- Sin hashtags
- Directo y que genere intriga o curiosidad
- Debe motivar al contacto a responder o consultar
- Tono muy personal y cercano""",

    'Zonaprop/Argenprop': """- Descripción experiencial de 200-400 palabras
- NO copies los datos técnicos (ya están en el portal)
- Describí la EXPERIENCIA de vivir ahí: la mañana, la tarde, el entorno, el estilo de vida
- Mencioná el barrio, el ambiente, los servicios cercanos
- Escribí para el comprador ideal específico
- Sin hashtags ni emojis
- Cierre con CTA para contactar""",
}

# ── Video script templates ───────────────────────────────────

VIDEO_SCRIPT_PROPERTY = """Creá un guión de video estructurado para {platform} sobre esta propiedad.

DATOS DE LA PROPIEDAD:
- Tipo: {tipo}
- Precio: {precio}
- Ubicación: {ubicacion}
- Metros cuadrados: {metros_cuadrados}
- Ambientes: {recamaras} | Baños: {banos}
- Características: {caracteristicas}
- Estado: {estado}

SPECS DEL VIDEO:
- Plataforma: {platform}
- Duración total: {duration} segundos
- Orientación: {orientation}

INSTRUCCIONES:
Devolvé ÚNICAMENTE un JSON válido, sin texto antes ni después, con esta estructura exacta:
{{
  "caption": "caption completo listo para publicar (con hashtags si aplica)",
  "voiceover": "narración completa del video de corrido, como si lo leyera el agente en off",
  "scenes": [
    {{
      "id": 1,
      "type": "hook",
      "duration": 4,
      "headline": "texto principal del gancho (máx 8 palabras, impactante)",
      "subtext": "frase de apoyo opcional (máx 10 palabras)"
    }},
    {{
      "id": 2,
      "type": "property",
      "duration": 5,
      "tipo": "{tipo}",
      "headline": "frase que describe la propiedad (máx 6 palabras)",
      "subtext": "ubicacion y precio de forma atractiva"
    }},
    {{
      "id": 3,
      "type": "stats",
      "duration": 6,
      "headline": "Los números",
      "stats": [
        {{"label": "m²", "value": "{metros_cuadrados}"}},
        {{"label": "Ambientes", "value": "{recamaras}"}},
        {{"label": "Baños", "value": "{banos}"}}
      ],
      "subtext": ""
    }},
    {{
      "id": 4,
      "type": "features",
      "duration": 8,
      "headline": "Lo que la hace especial",
      "bullets": ["característica 1", "característica 2", "característica 3"]
    }},
    {{
      "id": 5,
      "type": "price",
      "duration": 5,
      "label": "Precio",
      "headline": "{precio}",
      "subtext": "frase que justifica el valor o genera urgencia"
    }},
    {{
      "id": 6,
      "type": "cta",
      "duration": 5,
      "headline": "¿Te interesa?",
      "subtext": "frase que invita a contactar",
      "contact": "llamada a la acción del agente (máx 6 palabras)"
    }}
  ]
}}

Adaptá el texto al perfil del agente y al tono de {platform}.
Podés agregar o quitar escenas según necesites para llegar a {duration} segundos.
El JSON debe ser válido — sin comentarios, sin texto adicional."""

VIDEO_SCRIPT_BRAND = """Creá un guión de video de marca personal para {platform} sobre el tema: {topic}

TONO: {tone}

SPECS DEL VIDEO:
- Plataforma: {platform}
- Duración total: {duration} segundos
- Orientación: {orientation}

Devolvé ÚNICAMENTE un JSON válido con esta estructura:
{{
  "caption": "caption listo para publicar",
  "voiceover": "narración completa del video",
  "scenes": [
    {{
      "id": 1,
      "type": "hook",
      "duration": 4,
      "headline": "gancho que detiene el scroll",
      "subtext": ""
    }},
    {{
      "id": 2,
      "type": "content",
      "duration": 6,
      "headline": "primera idea clave",
      "subtext": "desarrollo breve"
    }},
    {{
      "id": 3,
      "type": "features",
      "duration": 8,
      "headline": "Lo que necesitás saber",
      "bullets": ["punto 1", "punto 2", "punto 3"]
    }},
    {{
      "id": 4,
      "type": "content",
      "duration": 6,
      "headline": "reflexión o dato sorprendente",
      "subtext": "contexto"
    }},
    {{
      "id": 5,
      "type": "cta",
      "duration": 5,
      "headline": "¿Querés saber más?",
      "subtext": "seguime para más contenido de {topic}",
      "contact": "llamada a la acción"
    }}
  ]
}}"""
