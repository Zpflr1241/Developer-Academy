import java.util.Arrays;

public class Main {
    // A: 최댓값 초기값을 0으로 둔다
    static int maxA(int[] a) {
        int max = 0;
        for (int v : a) {
            if (v > max) max = v;
        }
        return max;
    }

    // B: 마지막 원소를 순회에서 빠뜨린다
    static int maxB(int[] a) {
        int max = a[0];
        for (int i = 1; i < a.length - 1; i++) {
            if (a[i] > max) max = a[i];
        }
        return max;
    }

    // C: 정렬해서 마지막 값을 쓰지만 입력 배열을 제자리에서 바꾼다
    static int maxC(int[] a) {
        Arrays.sort(a);
        return a[a.length - 1];
    }

    static int run(char variant, int[] a) {
        switch (variant) {
            case 'A': return maxA(a);
            case 'B': return maxB(a);
            default:  return maxC(a);
        }
    }

    public static void main(String[] args) {
        String[] names = {"길이 1", "정렬됨", "역정렬", "모두 음수", "정렬 안 됨"};
        int[][] inputs = {{5}, {1, 2, 3}, {3, 2, 1}, {-5, -2, -9}, {4, 9, 1}};
        int[] expected = {5, 3, 3, -2, 9};

        for (char variant : new char[] {'A', 'B', 'C'}) {
            StringBuilder failed = new StringBuilder();
            for (int i = 0; i < inputs.length; i++) {
                int[] copy = inputs[i].clone();
                boolean ok = run(variant, copy) == expected[i] && Arrays.equals(copy, inputs[i]);
                if (!ok) {
                    failed.append(failed.length() == 0 ? "" : ", ").append(names[i]);
                }
            }
            System.out.println("결함 " + variant + " 검출 경계: " + (failed.length() == 0 ? "없음" : failed));
        }
    }
}
