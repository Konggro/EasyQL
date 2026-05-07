-- Жишээ 5: Олон шат бүхий нарийн pipeline
-- Ажилчдын цалингийн жагсаалтаас 500000-аас дээш цалинтайг сонгож,
-- зөвхөн нэр, цалинг харуулаад, цалинг 1000-аар хуваах (мянган нэгж)

jagsaalt(
  bichleg(ner: Bat,   tushaal: Meneger,    tsalin: 800000),
  bichleg(ner: Bold,  tushaal: Injenier,   tsalin: 650000),
  bichleg(ner: Saraa, tushaal: Designer,   tsalin: 450000),
  bichleg(ner: Damba, tushaal: Developer,  tsalin: 720000),
  bichleg(ner: Oyun,  tushaal: Accountant, tsalin: 380000)
) |> shuuh(tsalin > 500000) |> songoh(ner, tsalin) |> huvirgah(tsalin / 1000)
