import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);   // 표준 입력을 읽는 Scanner를 만든다

        int n = sc.nextInt();            // 정수 토큰 하나
        long big = sc.nextLong();        // int 범위를 넘는 정수 토큰 하나
        double rate = sc.nextDouble();   // 실수 토큰 하나
        String word = sc.next();         // 공백 없는 단어 토큰 하나
        sc.nextLine();                   // word 뒤에 남은 줄의 나머지(줄바꿈)를 버린다
        String line = sc.nextLine();     // 다음 줄 전체 (공백 포함)

        System.out.printf("n = %d%n", n);
        System.out.printf("big = %d%n", big);
        System.out.printf("rate = %.2f%n", rate);
        System.out.printf("word = [%s]%n", word);
        System.out.printf("line = [%s]%n", line);
    }
}
