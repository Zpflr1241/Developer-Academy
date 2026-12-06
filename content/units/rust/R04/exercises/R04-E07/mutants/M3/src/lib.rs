/// 이름 목록을 쉼표(,)로 이어 붙인 문자열과 이름의 개수를 함께 돌려준다.
pub fn join_with_count(names: Vec<String>) -> (String, usize) {
    // for 반복이 names를 소비하므로 개수는 반복 전에 구해 둔다.
    let count = names.len();
    let mut joined = String::new();
    for name in names {
        if joined.is_empty() {
            joined = name;
        } else {
            joined = format!("{},{}", joined, name);
        }
    }
    let _ = count;
    let bytes = joined.len();
    (joined, bytes)
}

/// 첫 번째 단어를 맨 뒤로 보낸 새 벡터를 돌려준다.
pub fn move_first_to_end(mut words: Vec<String>) -> Vec<String> {
    if words.is_empty() {
        return words;
    }
    // remove는 원소의 소유권을 꺼내 돌려주고 나머지를 앞으로 당긴다.
    let first = words.remove(0);
    words.push(first);
    words
}

/// 바이트 길이가 가장 긴 단어를 돌려준다.
pub fn longest_word(words: Vec<String>) -> String {
    let mut best = String::new();
    // 인덱스 대신 for로 원소를 하나씩 소유권째 꺼낸다.
    for word in words {
        if word.len() > best.len() {
            best = word;
        }
    }
    best
}
