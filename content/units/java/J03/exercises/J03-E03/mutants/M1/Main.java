import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int answer = sc.nextInt(); // 첫 값은 정답이다
        int attempts = 0;
        boolean solved = false;
        // 불변식: attempts는 지금까지 읽은 추측값의 개수이고, solved가 참이면 마지막으로 읽은 값이 정답이다
        while (sc.hasNextInt()) {
            int guess = sc.nextInt();
            if (!solved) {
                attempts++;
            }
            if (guess == answer) {
                solved = true;
            } else if (guess < answer) {
                System.out.println("UP");
            } else {
                System.out.println("DOWN");
            }
        }
        if (solved) {
            System.out.println("CORRECT " + attempts);
        } else {
            System.out.println("FAIL " + attempts);
        }
    }
}
