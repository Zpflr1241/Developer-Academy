// 본문에서 javap -c로 바이트코드를 읽어 볼 프로그램이다.
// 지역 변수 세 개와 덧셈 한 번, 출력 한 번으로 이루어져 있다.
public class Main {
    public static void main(String[] args) {
        int a = 2;
        int b = 3;
        int sum = a + b;
        System.out.println(sum);
    }
}
