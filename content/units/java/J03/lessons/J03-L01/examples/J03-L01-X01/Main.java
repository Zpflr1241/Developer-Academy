import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int score = sc.nextInt();

        // 높은 기준부터 검사한다. 앞 조건이 거짓일 때만 다음 조건을 본다.
        String right;
        if (score >= 90) {
            right = "A";
        } else if (score >= 80) {
            right = "B";
        } else if (score >= 60) {
            right = "C";
        } else {
            right = "F";
        }

        // 가장 느슨한 조건을 맨 앞에 두면 뒤의 분기는 실행되지 않는다.
        String wrong;
        if (score >= 60) {
            wrong = "C";
        } else if (score >= 80) {
            wrong = "B";
        } else if (score >= 90) {
            wrong = "A";
        } else {
            wrong = "F";
        }

        System.out.println("score = " + score);
        System.out.println("올바른 순서: " + right);
        System.out.println("잘못된 순서: " + wrong);
    }
}
