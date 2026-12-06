/// 이름 목록을 쉼표(,)로 이어 붙인 문자열과 이름의 개수를 함께 돌려준다.
pub fn join_with_count(names: Vec<String>) -> (String, usize) {
    let mut joined = String::new();
    for name in names {
        if joined.is_empty() {
            joined = name;
        } else {
            joined = format!("{},{}", joined, name);
        }
    }
    (joined, names.len())
}

/// 첫 번째 단어를 맨 뒤로 보낸 새 벡터를 돌려준다.
pub fn move_first_to_end(words: Vec<String>) -> Vec<String> {
    if words.is_empty() {
        return words;
    }
    let first = words[0];
    let mut rest = Vec::new();
    for i in 1..words.len() {
        rest.push(words[i]);
    }
    rest.push(first);
    rest
}

/// 바이트 길이가 가장 긴 단어를 돌려준다.
pub fn longest_word(words: Vec<String>) -> String {
    let mut best = String::new();
    for i in 0..words.len() {
        if words[i].len() > best.len() {
            best = words[i];
        }
    }
    best
}
