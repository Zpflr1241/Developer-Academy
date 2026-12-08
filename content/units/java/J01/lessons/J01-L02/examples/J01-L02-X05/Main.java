// J01-L02-X04에서 세미콜론만 고친 프로그램이다.
// 구문 오류가 사라지자 그 뒤 단계(타입 검사)의 오류가 비로소 보고된다.
public class Main {
    public static void main(String[] args) {
        int count = "three";
        System.out.println(count);
    }
}
