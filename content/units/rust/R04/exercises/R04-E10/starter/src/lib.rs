/// 바이트 길이가 limit 이하인 단어는 앞 벡터, 그보다 긴 단어는 뒤 벡터에 담아 (짧은 것들, 긴 것들)로 돌려준다.
/// 각 벡터 안의 순서는 입력 순서를 유지한다.
pub fn split_by_len(words: Vec<String>, limit: usize) -> (Vec<String>, Vec<String>) {
    todo!("구현하세요")
}

/// 두 벡터의 원소를 a[0], b[0], a[1], b[1], ... 순으로 번갈아 합친다.
/// 한쪽이 먼저 끝나면 다른 쪽의 남은 원소를 순서대로 뒤에 이어 붙인다.
pub fn interleave(a: Vec<String>, b: Vec<String>) -> Vec<String> {
    todo!("구현하세요")
}

/// 벡터의 벡터를 앞에서부터 차례로 이어 붙여 하나의 벡터로 만든다.
pub fn flatten_groups(groups: Vec<Vec<String>>) -> Vec<String> {
    todo!("구현하세요")
}
