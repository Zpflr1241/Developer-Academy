/// "<이름>: <바이트 길이>" 형태의 보고 문자열을 만든다.
pub fn name_report(name: String) -> String {
    let len = name.len();
    format!("{}: {}", name, len)
}

/// 소문자 모음 a, e, i, o, u의 개수를 세고 단어의 소유권을 돌려준다. (도우미 함수)
fn count_vowels(word: String) -> (String, usize) {
    let mut n = 0;
    for c in word.chars() {
        match c {
            'a' | 'e' | 'i' | 'o' | 'u' | 'A' | 'E' | 'I' | 'O' | 'U' => n += 1,
            _ => {}
        }
    }
    (word, n)
}

/// "<단어>: 모음 <개수>개" 형태의 설명 문자열을 만든다.
pub fn describe(word: String) -> String {
    let (word, vowels) = count_vowels(word);
    format!("{}: 모음 {}개", word, vowels)
}

/// 내림차순으로 정렬한다. (도우미 함수)
fn sort_desc(mut v: Vec<i32>) -> Vec<i32> {
    v.sort();
    v.reverse();
    v
}

/// (내림차순으로 정렬한 벡터, 정렬 전 원소 개수)를 반환한다.
pub fn summarize(v: Vec<i32>) -> (Vec<i32>, usize) {
    let count = v.len();
    let sorted = sort_desc(v);
    (sorted, count)
}

/// (원본, 백업) 두 개의 독립된 String을 반환한다. 둘의 내용은 같다.
pub fn make_backup(s: String) -> (String, String) {
    (s.clone(), s)
}
