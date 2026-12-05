# LegacyRisk AI

**Tópicos em Engenharia de Software — Trabalho Integrador: LegacyTech**

Prova de conceito para apoiar a evolução de sistemas legados Python. Combina análise estática, grafos e IA generativa para separar o risco de manter uma dívida do risco de intervir nela.

## Problema e fundamentação

Sistemas legados entregam valor, mas mudanças acumuladas, pressão por prazos e conhecimento incompleto podem gerar dívida arquitetural (acoplamento e ciclos), de implementação (complexidade) e de testes (evidência insuficiente de proteção contra regressões). O principal é o esforço de tratamento; os juros são custos adicionais de manutenção ao longo do tempo. Os índices desta PoC são proxies de risco, não medidas monetárias de principal ou juros.

## Proposta e originalidade

Destina-se a desenvolvedores e mantenedores. Ao contrário de simplesmente solicitar avaliação de código a um chatbot, o motor extrai evidências reproduzíveis, constrói um grafo dirigido de imports, identifica componentes fortemente conexos e calcula dois índices independentes. A IA interpreta as evidências e propõe pré-condições, testes e critérios de aceitação. A contribuição é a combinação e a sequência segura de tratamento, não a alegação de ineditismo científico.

## Executar

Python 3.10 ou superior.

```bash
git clone https://github.com/Islayder/LegacyRisk-AI.git
cd LegacyRisk-AI
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py
```

Selecione o exemplo simulado ou envie ZIP com arquivos Python. A análise estática funciona sem chave. Para gerar o plano por IA, informe uma chave da API OpenAI na interface ou configure OPENAI_API_KEY no ambiente. Modelo padrão: gpt-4o-mini (configurável). A API pode gerar custos. Não publique credenciais.

## Método

AST identifica imports; Radon calcula complexidade ciclomática; NetworkX identifica ciclos e predecessores transitivos. A seta A → B indica que A importa B. Um módulo é considerado com vínculo de teste quando um arquivo identificado pelo nome ou diretório de teste o importa diretamente.

- Permanência = min(100, 5 × max(0, CC máxima − 1) + 10 × dependências diretas + 25 × indicador de ciclo).
- Intervenção = min(100, 10 × dependentes transitivos + 5 × dependentes diretos + 25 × indicador de ausência de vínculo de teste + 20 × indicador de ciclo).

Pesos experimentais, definidos para a PoC; não calibrados empiricamente. A ordem inicial é por permanência e, em empate, intervenção. Intervenção alta recomenda proteção prévia, não abandono do tratamento. Funções/blocos com CC ≥ 6 são destacados.

## Demonstração verificável

O exemplo em demo.py é um sistema de pedidos simulado, não um sistema real. orders.py e payments.py têm dependência circular; database.py tem três dependentes transitivos. A opção de inclusão de teste acrescenta um arquivo de teste de caracterização à entrada e deve reduzir o índice de intervenção de payments.py em 25 pontos, mantendo a permanência. Isso demonstra sensibilidade a uma evidência modificada, não cobertura efetiva nem execução dos testes do sistema analisado.

```bash
python -m unittest discover -s tests -v
```

Os testes verificam ciclo, impacto, complexidade, mudança de índice, leitura ZIP e tratamento de erro sintático. O JSON de evidências pode ser baixado pela interface.

## IA, benefícios e limitações

A IA recebe métricas e nomes dos arquivos, sem código-fonte, e sugere ações verificáveis. Pode alucinar, interpretar mal nomes ou produzir recomendações inadequadas; nenhuma mudança é aplicada automaticamente. Revise as sugestões com responsáveis pelo sistema. Não envie nomes confidenciais sem autorização. A análise não executa o código recebido. Imports dinâmicos, alguns imports relativos, aliases ambíguos e dependências em outras linguagens podem escapar. Vínculo estático de teste não significa cobertura; ausência de vínculo não prova ausência de testes. Centralidade não equivale a criticidade de negócio. A análise não prova que existe dívida: aponta indícios a validar.

Não implementados: cobertura real, histórico Git, cálculo econômico de juros, integração CI e refatoração automática. A chamada real à API depende de credenciais e disponibilidade externa.

## Inspiração

- [Arcan](https://docs.arcan.tech/): análise de dívida arquitetural.
- [ATDx](https://github.com/S2-group/ATDx): indicadores quantitativos de dívida arquitetural.
- [AnaConDebt](https://research.chalmers.se/en/publication/252439): avaliação de juros e priorização.
- [Radon](https://radon.readthedocs.io/): métricas de código.
- [NetworkX](https://networkx.org/): análise de grafos.

Assistência de IA generativa utilizada na elaboração da implementação e documentação; resultados devem ser revisados pelo responsável pela entrega.
