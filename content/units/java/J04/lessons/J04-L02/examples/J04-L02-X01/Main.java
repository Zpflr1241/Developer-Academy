import java.util.Arrays;

public class Main {
    public static void main(String[] args) {
        int[] a = {1, 2, 3};
        int[] b = a;          // 배열이 아니라 참조 값이 복사된다
        b[0] = 9;
        System.out.println("a = " + Arrays.toString(a));
        System.out.println("a == b : " + (a == b));

        int[] c = {9, 2, 3};  // 내용은 같지만 별개의 배열 객체
        System.out.println("a == c : " + (a == c));
        System.out.println("equals : " + Arrays.equals(a, c));

        b = new int[] {7, 7};  // b만 다른 객체를 가리키게 된다
        System.out.println("a = " + Arrays.toString(a));
        System.out.println("b = " + Arrays.toString(b));
    }
}
