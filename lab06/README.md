# Lab06 - Artigo de Dataset Público

Estrutura de pastas:

~~~
├── README.md                          <- análise do artigo
├── lab06.pdf                          <- versão em PDF entregue em 2021
└── eventnarrative_a_large_scale_e.pdf <- artigo analisado (Colas et al., NeurIPS 2021)
~~~

# Aluno
* `218733`: `Joao Pedro de Moraes Bonucci`

# Análise do Artigo `EventNarrative: A large-scale Event-centric Dataset for Knowledge Graph-to-Text Generation`

| campo | valor |
|---|---|
| referência | COLAS, Anthony; SADEGHIAN, Ali; WANG, Yue; WANG, Daisy Zhe. *EventNarrative: A large-scale Event-centric Dataset for Knowledge Graph-to-Text Generation*. NeurIPS 2021 Datasets and Benchmarks Track (Round 1), University of Florida, p. 1–13, 2021. Disponível em: <https://openreview.net/forum?id=3ZQqjt_Q6b>. Acesso em: 25 set. 2021. |
| link | <https://openreview.net/forum?id=3ZQqjt_Q6b> ([cópia local em PDF](eventnarrative_a_large_scale_e.pdf)) |
| dataset | <https://www.kaggle.com/datasets/acolas1/eventnarrative> |
| formato | `JSON` |
| entrega PDF | [lab06.pdf](lab06.pdf) |

## Resumo

> O artigo apresenta o **EventNarrative**, um dataset público e paralelo voltado à tarefa de *knowledge graph-to-text generation* (geração de texto a partir de grafos de conhecimento), com cerca de 230 mil pares de subgrafos e narrativas fortemente acoplados. O trabalho busca suprir a lacuna em Processamento de Linguagem Natural por bases em larga escala, ricas e menos esparsas, reduzindo a desconexão entre as triplas presentes no grafo de entrada e o texto de referência gerado.
>
> Diferentemente de bases anteriores focadas em entidades isoladas, o banco proposto organiza a coleta em torno de **eventos**, integrando indivíduos, tempo, localização e relações causais/participativas em um mesmo subgrafo. Os dados foram construídos a partir da integração entre **Wikidata**, **Wikipedia** e **EventKG**.

## Perguntas de pesquisa/análises

Com o dataset EventNarrative (pares estruturados de subgrafos de eventos e textos narrativos alinhados), é possível investigar perguntas como:

1. **Fidelidade factual (*faithfulness*) na geração grafo-para-texto:** modelos *sequence-to-sequence* (como BART e T5) conseguem verbalizar atributos temporais e múltiplos participantes de um evento sem omitir triplas nem alucinar fatos ausentes no subgrafo?
2. **Impacto da estrutura centrada em eventos vs. centrada em entidades:** treinar geradores em grafos centrados em eventos (EventNarrative) melhora a coerência narrativa e a cobertura de relações complexas em comparação com benchmarks centrados em entidades (como WebNLG e AGENDA)?
3. **Generalização *zero-shot* entre tipos de eventos:** quão bem modelos treinados em tipos frequentes de eventos (por exemplo, competições esportivas ou eleições) generalizam para categorias raras ou não vistas do Wikidata/EventKG?
4. **Correlação entre topologia do subgrafo e complexidade textual:** como o número de triplas, o grau médio e a densidade de propriedades temporais influenciam o comprimento da narrativa gerada e métricas de qualidade (BLEU, METEOR, BERTScore e avaliação humana)?

## Trabalhos relacionados

### Iniciativas parecidas
* Yunmo Chen, Tongfei Chen, Seth Ebner, Aaron Steven White, and Benjamin Van Durme. *Reading the manual: Event extraction as definition comprehension*. In Proceedings of the Fourth Workshop on Structured Prediction for NLP, pages 74–83, 2020.
* Xinya Du and Claire Cardie. *Event extraction by answering (almost) natural questions*. In Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing (EMNLP), pages 671–683, 2020.
* Sha Li, Heng Ji, and Jiawei Han. *Document-level event argument extraction by conditional generation*. In Proceedings of the 2021 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies, pages 894–908, 2021.

### Bancos de dados relacionados
* **CNN/DM dataset**
  * Karl Moritz Hermann, Tomáš Kočiský, Edward Grefenstette, Lasse Espeholt, Will Kay, Mustafa Suleyman, and Phil Blunsom. *Teaching machines to read and comprehend*. In Advances in Neural Information Processing Systems (NeurIPS), volume 28, pages 1693–1701, 2015.
  * Ramesh Nallapati, Bowen Zhou, Cicero dos Santos, Caglar Gulcehre, and Bing Xiang. *Abstractive text summarization using sequence-to-sequence RNNs and beyond*. In Proceedings of the 20th SIGNLL Conference on Computational Natural Language Learning (CoNLL), pages 280–290, 2016.
* **Gigaword Dataset**
  * Alexander M. Rush, Sumit Chopra, and Jason Weston. *A neural attention model for abstractive sentence summarization*. In Proceedings of the 2015 Conference on Empirical Methods in Natural Language Processing (EMNLP), pages 379–389, 2015.
* **Persona-Chat Dataset**
  * Saizheng Zhang, Emily Dinan, Jack Urbanek, Arthur Szlam, Douwe Kiela, and Jason Weston. *Personalizing dialogue agents: I have a dog, do you have pets too?* In Proceedings of the 56th Annual Meeting of the Association for Computational Linguistics (ACL), volume 1, pages 2204–2213, 2018.
* **DSTC7 Dataset**
  * Michel Galley, Chris Brockett, Xiang Gao, Jianfeng Gao, and Bill Dolan. *Grounded response generation task at DSTC7*. In AAAI Dialog System Technology Challenges Workshop, 2019.
* **CoQA Dataset**
  * Siva Reddy, Danqi Chen, and Christopher D. Manning. *CoQA: A conversational question answering challenge*. Transactions of the Association for Computational Linguistics, 7:249–266, 2019.
* **AGENDA Dataset**
  * Rik Koncel-Kedziorski, Dhanush Bekal, Yi Luan, Mirella Lapata, and Hannaneh Hajishirzi. *Text generation from knowledge graphs with graph transformers*. In Proceedings of the 2019 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies (NAACL-HLT), volume 1, pages 2284–2293, 2019.
* **WebNLG Challenge dataset**
  * Claire Gardent, Anastasia Shimorina, Shashi Narayan, and Laura Perez-Beltrachini. *Creating training corpora for NLG micro-planning*. In Proceedings of the 55th Annual Meeting of the Association for Computational Linguistics (ACL), 2017.
* **GenWiki dataset**
  * Zhijing Jin, Qipeng Guo, Xipeng Qiu, and Zheng Zhang. *GenWiki: A dataset of 1.3 million content-sharing text and graphs for unsupervised graph-to-text generation*. In Proceedings of the 28th International Conference on Computational Linguistics (COLING), pages 2398–2409, 2020.
