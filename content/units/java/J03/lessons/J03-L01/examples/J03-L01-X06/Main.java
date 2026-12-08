import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int score = sc.nextInt();
        String result;
        if (score >= 60) {
            result = "합격";
        }
        System.out.println(result);
    }
}
