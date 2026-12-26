\version "2.24.0"
\header { title = "Harbour Walls" tagline = ##f }
melody = \absolute {
  \clef treble \tempo 4 = 92
  \key g \major \time 4/4 d'4 g'4 a'4 b'4 |
  c''2 a'2 |
  b'4. a'8 g'4 e'4 |
  d'2. r4 |
  \break e'8 fis'8 g'4 a'2 |
  b'8 a'8 g'8 fis'8 e'4 g'4 |
  a'2 d''2 |
  b'1 |
  g'4 c''4 b'4. a'8 |
  \break fis'2 r2 |
  g'8 a'8 b'8 c''8 d''4 cis''4 |
  d''4. e''8 d''4 b'4 |
  a'4 fis'4 d'4 r4 |
  g'1 |
}
words = \lyricmode { low lamps are lit on har -- bour walls we go down slow -- ly by the sil -- ver sea turn -- ing home the bells ring out and all the boats come in o -- ver the qui -- et wa -- ter now }
\score { << \new Voice = "v" \melody \new Lyrics \lyricsto "v" \words >> \layout { } }
