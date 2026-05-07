-- Жишээ 4: Inline өгөгдөл ашиглан бүтэн pipeline
-- Бараа жагсаалтаас үнэ > 100 байгааг сонгож, үнийг 2-оор үржүүлэх

jagsaalt(
  bichleg(ner: Apple,  une: 150),
  bichleg(ner: Banana, une: 80),
  bichleg(ner: Mango,  une: 200),
  bichleg(ner: Grape,  une: 60)
) |> shuuh(une > 100) |> songoh(ner, une) |> huvirgah(une * 2)
