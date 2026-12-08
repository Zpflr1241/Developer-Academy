public class Main {
    public static void main(String[] args) {
        char c = 'A';
        System.out.println(c);
        System.out.println((int) c);
        System.out.println(c + 1);                 // char + int -> int
        System.out.println((char) (c + 1));
        System.out.println((char) ('a' + 2));
        System.out.println('a' + 'b');             // 두 char의 합은 int
        System.out.println("" + 'a' + 'b');        // 문자열 결합과 구분한다

        char d = '7';
        int digit = d - '0';                       // 숫자 문자를 수로
        System.out.println(digit);
        System.out.println(digit * 2);
        System.out.println((char) ('0' + 5));      // 수를 숫자 문자로

        char e = 'x';
        e++;                                       // 복합 대입과 증감은 캐스트가 숨어 있다
        System.out.println(e);
        e += 1;
        System.out.println(e);

        // 대문자와 소문자는 코드 값이 32 차이난다
        System.out.println((char) ('c' - 'a' + 'A'));
        System.out.println('a' - 'A');

        // char는 부호 없는 16비트
        char top = '\uffff';
        System.out.println((int) top);
        System.out.println((int) Character.MAX_VALUE);
        System.out.println((char) 65);
        System.out.println(Character.isDigit('7'));
        System.out.println(Character.isLetter('7'));
    }
}
