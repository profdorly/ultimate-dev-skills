# Síntese preliminar das skills avaliadas

Esta síntese reúne os relatórios existentes. Não acrescenta sessões pagas nem modifica as skills. Foram concluídos 11 pares: debugging (2), database-migrations (4) e testing (5), distribuídos por apenas cinco projetos/tarefas. Os pares repetem as tarefas; não representam 11 problemas independentes. Há ainda tentativas interrompidas e uma sessão de migração concluída sem um par completo, registradas nos relatórios correspondentes.

| Skill | Escopo | Evidência observada | Decisão preliminar |
| --- | --- | --- | --- |
| debugging | Um problema de arredondamento; um par Luna e um Terra | Ambos corrigem o cálculo. No Terra, o novo teste do controle também passa com o bug original; o novo teste com a skill distingue o bug. No Luna ambos distinguem. | Manter; sinal pontual de valor no teste de regressão. Priorizar repetição em bugs distintos. |
| database-migrations | Quatro pares Luna em dois pequenos projetos SQLite | Com e sem skill passam nos critérios automáticos. Revisão técnica do experimentador aceita os planos; não é cega/independente. Um par adicional ficou incompleto por limite. | Manter provisoriamente; benefício adicional ainda não demonstrado. Suspender repetição das mesmas tarefas fáceis. |
| testing | Cinco pares: três Luna, dois Terra, em dois projetos | Todos detectam os defeitos selecionados na checagem adequada. Nos cinco logs com skill, o agente demonstra falhas dos novos testes; nos controles não há demonstração comparável. | Manter; evidência de mudança no processo, com custo adicional, sem vantagem demonstrada na qualidade final medida. |

## Mudanças recomendadas nas skills

Estas são propostas a validar, não melhorias já comprovadas nem alterações já realizadas.

- **testing, prioridade alta:** oferecer um procedimento curto e seguro de demonstração de falha, em cópia temporária ou por substituição em memória, sem alterar o produto entregue; reconhecer tanto uma asserção que falha quanto uma exceção inesperada causada pelo defeito, distinguindo-as de importação/sintaxe/setup; conferir o comando disponível e evitar sintaxe Bash em `/bin/sh`. Investigar uma versão mais econômica que agrupe demonstrações sem abandonar a evidência por comportamento. Não remover silenciosamente a regra de demonstrar falhas: ela é justamente a prática adicional observada.
- **debugging, prioridade alta:** tornar mais operacional a verificação de que o teste novo falha na versão original e passa na corrigida, guardando comandos e resultados; verificar se existe Git antes de consultar histórico/status, e usar cópias temporárias quando não existe. O teste do controle Terra mostra o valor dessa exigência; a skill já a contém, por isso trata-se de reforçar sua execução, não inventar uma regra ausente.
- **database-migrations, prioridade de validação:** explicitar a drenagem de escritores antigos e a reconciliação de valores antes de trocar a coluna de leitura; `WHERE coluna_nova IS NULL` sozinho pode deixar valores antigos na coluna nova. Conferir se o executor realmente envolve a migração em transação; testar recuperação com dados escritos após a migração. Distinguir recuperação da aplicação, reversão do esquema e retenção dos dados. São precauções sugeridas por revisão, não falhas de perda de dados observadas nas sessões.

## Mudanças necessárias no benchmark

1. Validar e congelar o avaliador antes das novas sessões, incluindo erros de comportamento esperados pelo teste, arquivos compilados do Python e implementações alternativas válidas. Preservar resultados originais e análises posteriores quando houver correções.
2. Usar problemas que o controle nem sempre resolva, sem o enunciado prescrever a solução. O segundo projeto de migração já especificava a tabela auxiliar; isso limita a capacidade de revelar uma vantagem da skill.
3. Medir a qualidade do produto, a prática adicional e o custo separadamente. Uma nota alta isolada não mede eficácia comparativa. Falhas de infraestrutura e perdas críticas ficam fora das médias de qualidade.
4. Congelar uma revisão candidata da skill e comparar sua versão original com a candidata em tarefas novas, mantendo controle sem skill. Não alterar a skill durante uma rodada.
5. Manter a revisão do experimentador identificada como não independente/não cega; obter revisão independente e conferir privacidade antes de alegações públicas.

## Decisões

Nenhuma skill tem evidência suficiente para descarte. Não há avaliação das demais skills do repositório. O investimento imediato deve ser em avaliadores mais robustos e tarefas discriminantes, não em mais repetições das tarefas atuais. Luna permanece o padrão econômico de triagem; Terra é usado em pequenas comparações que respondam uma pergunta concreta. Isso é decisão de orçamento, não ranking geral de modelos.

Para reduzir ou abandonar uma skill, exigir evidência repetida, em problemas variados, de pior qualidade, custo sem benefício relevante ou falhas críticas atribuíveis às suas instruções. Ainda não temos esse conjunto de evidências. Também não há base para anunciar eficácia geral comprovada.

## Relatórios de origem

- [Debugging Luna](LUNA-PILOT-REPORT.md) e [Terra](TERRA-PILOT-REPORT.md).
- [Migração inicial](LUNA-MIGRATION-REPORT.md), [repetições](LUNA-MIGRATION-REPEATS-REPORT.md), [projeto legado](LUNA-LEGACY-STUDY-REPORT.md) e [revisão técnica](MIGRATION-TECHNICAL-REVIEW.md).
- [Testing Luna](LUNA-TESTING-STUDY-REPORT.md), [Terra](TERRA-TESTING-REPORT.md) e [reembolsos](REFUND-STUDY-REPORT.md).

Custos reportados são estimativas por tokens, não faturamento reconciliado; tentativas antigas com consumo desconhecido não podem ser tratadas como gratuitas. Nada foi publicado ou enviado ao GitHub.
