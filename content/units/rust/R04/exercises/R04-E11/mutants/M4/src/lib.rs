/// (이름, 부서, 나이) 레코드에서 이름의 바이트 길이를 구해, 길이와 레코드 전체를 함께 돌려준다.
pub fn name_length_and_record(record: (String, String, u32)) -> (usize, (String, String, u32)) {
    // 이름을 꺼내(이동) 가면 record를 통째로 돌려줄 수 없다. 이동하지 않고 길이만 읽는다.
    let length = record.0.chars().count();
    (length, record)
}

/// primary가 비어 있지 않으면 (primary, fallback), 비어 있으면 (fallback, primary)로 돌려준다.
pub fn order_by_priority(primary: String, fallback: String) -> (String, String) {
    // 두 값이 한 분기 안에서 함께 이동하도록 분기마다 튜플을 만든다.
    if primary.is_empty() {
        (fallback, primary)
    } else {
        (primary, fallback)
    }
}

/// 단어를 이어 붙여 덩어리를 만든다. 다음 단어를 붙이면 바이트 길이가 limit을 넘고
/// 현재 덩어리가 비어 있지 않으면, 현재 덩어리를 결과에 넣고 새 덩어리를 시작한다.
pub fn chunk_words(words: Vec<String>, limit: usize) -> Vec<String> {
    let mut chunks = Vec::new();
    let mut current = String::new();
    for word in words {
        if !current.is_empty() && current.len() + word.len() > limit {
            chunks.push(current);
            // 이동된 변수에 새 값을 넣어 다시 쓸 수 있게 한다.
            current = String::new();
        }
        current = format!("{}{}", current, word);
    }
    if !current.is_empty() {
        chunks.push(current);
    }
    chunks
}
