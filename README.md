# ISO 17025 - Z-Proficiency

Aplicação de controle de consultorias para a Z-Proficiency, com foco em:

- Gestão detalhada de consultorias por cliente.
- Plano de ação 5W2H com tarefas e prazos.
- Checklist técnico de requisitos da ISO/IEC 17025:2017.
- Portal do cliente para acompanhar progresso e enviar evidências.

## Como executar

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Perfis de demonstração

- `rodrigo / 123` → admin
- `carla / 123` → consultor
- `cliente / 123` → cliente
