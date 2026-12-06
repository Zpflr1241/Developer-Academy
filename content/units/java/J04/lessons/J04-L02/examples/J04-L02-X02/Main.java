import java.util.Arrays;

public class Main {
    static void setFirst(int[] p) {
        p[0] = 100;           // 같은 객체의 원소를 바꾼다
    }

    static void replace(int[] p) {
        p = new int[] {-1, -1, -1};  // 지역 매개변수만 새 객체를 가리킨다
        p[0] = 55;
    }

    static void bump(int n) {
        n = n + 1;            // 기본형은 값이 복사된다
    }

    public static void main(String[] args) {
        int[] arr = {1, 2, 3};
        setFirst(arr);
        System.out.println("setFirst : " + Arrays.toString(arr));

        replace(arr);
        System.out.println("replace  : " + Arrays.toString(arr));

        int x = 5;
        bump(x);
        System.out.println("bump     : " + x);
    }
}
