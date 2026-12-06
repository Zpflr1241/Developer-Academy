import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class ArrayOpsPublicTest {
    @Test
    @DisplayName("reversed: 홀수 길이 배열을 뒤집은 결과를 반환한다")
    void reversedOdd() {
        assertArrayEquals(new int[]{5, 4, 3, 2, 1}, ArrayOps.reversed(new int[]{1, 2, 3, 4, 5}));
    }

    @Test
    @DisplayName("reversed: 호출 후에도 원본 배열은 그대로다")
    void reversedKeepsOriginal() {
        int[] original = {1, 2, 3, 4};
        ArrayOps.reversed(original);
        assertArrayEquals(new int[]{1, 2, 3, 4}, original);
    }

    @Test
    @DisplayName("rotatedLeft: 왼쪽으로 1칸 회전한다")
    void rotatedByOne() {
        assertArrayEquals(new int[]{2, 3, 4, 1}, ArrayOps.rotatedLeft(new int[]{1, 2, 3, 4}, 1));
    }

    @Test
    @DisplayName("rotatedLeft: 길이보다 작은 k만큼 왼쪽으로 회전한다")
    void rotatedByTwo() {
        assertArrayEquals(new int[]{3, 4, 5, 1, 2}, ArrayOps.rotatedLeft(new int[]{1, 2, 3, 4, 5}, 2));
    }

    @Test
    @DisplayName("rotatedLeft: k가 0이면 같은 내용의 배열이다")
    void rotatedByZero() {
        assertArrayEquals(new int[]{7, 8, 9}, ArrayOps.rotatedLeft(new int[]{7, 8, 9}, 0));
    }

    @Test
    @DisplayName("rotatedLeft: 빈 배열은 어떤 k에서도 예외 없이 빈 배열을 반환한다")
    void rotatedEmpty() {
        assertArrayEquals(new int[0], ArrayOps.rotatedLeft(new int[0], 0));
        assertArrayEquals(new int[0], ArrayOps.rotatedLeft(new int[0], 5));
    }
}
