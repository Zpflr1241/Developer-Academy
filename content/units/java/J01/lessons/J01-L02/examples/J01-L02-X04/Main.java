// 오류가 두 개 있다.
//   7번 줄: 문자열을 int 변수에 대입한다 (타입 오류)
//   8번 줄: 문장 끝의 세미콜론이 빠졌다 (구문 오류)
// javac는 이 중 무엇을 보고하는가?
public class Main {
    public static void main(String[] args) {
        int count = "three";
        System.out.println(count)
    }
}
