/**
 * a_bogus 参数生成器 - 适用于番茄小说(fanqienovel)等字节跳动平台
 * 
 * 用法:
 *   node generate_abogus.js <url_query_string> <user_agent>
 * 
 * 示例:
 *   node generate_abogus.js "aid=2503&app_name=muye_novel&page_count=-1&page_index=0&msToken=xxx" "Mozilla/5.0 ..."
 */

const {
    rc4_encrypt,
    SM3,
    result_encrypt,
    gener_random,
} = require('@moonr/abogus');

/**
 * 为番茄小说定制的 a_bogus 生成函数
 * @param {string} url_search_params - URL查询参数字符串(不含a_bogus)
 * @param {string} user_agent - User-Agent字符串
 * @param {object} options - 配置选项
 * @returns {string} a_bogus参数值
 */
function generate_a_bogus_custom(url_search_params, user_agent, options = {}) {
    const {
        aid = 2503,           // 番茄小说的aid
        pageId = 6241,
        suffix = "cus",
        Arguments = [0, 1, 14],
        // 窗口环境字符串: screenWidth|innerHeight|screenWidth|clientHeight|...
        window_env_str = "1536|747|1536|834|0|30|0|0|1536|834|1536|864|1525|747|24|24|Win32"
    } = options;

    let sm3 = new SM3();
    let start_time = Date.now();

    // 进行3次加密处理
    // 1: url_search_params 两次 SM3 的结果
    let url_search_params_list = sm3.sum(sm3.sum(url_search_params + suffix));
    // 2: 对后缀两次 SM3 的结果
    let cus = sm3.sum(sm3.sum(suffix));
    // 3: 对 UA 处理后的结果
    let ua = sm3.sum(result_encrypt(rc4_encrypt(user_agent, String.fromCharCode.apply(null, [0.00390625, 1, 14])), "s3"));

    let end_time = Date.now();

    let b = {
        8: 3,
        10: end_time,
        15: {
            "aid": aid,
            "pageId": pageId,
            "boe": false,
            "ddrt": 7,
            "paths": {
                "include": [{}, {}, {}, {}, {}, {}, {}],
                "exclude": []
            },
            "track": { "mode": 0, "delay": 300, "paths": [] },
            "dump": true,
            "rpU": ""
        },
        16: start_time,
        18: 44,
        19: [1, 0, 1, 5],
    };

    // 3次加密开始时间
    b[20] = (b[16] >> 24) & 255;
    b[21] = (b[16] >> 16) & 255;
    b[22] = (b[16] >> 8) & 255;
    b[23] = b[16] & 255;
    b[24] = (b[16] / 256 / 256 / 256 / 256) >> 0;
    b[25] = (b[16] / 256 / 256 / 256 / 256 / 256) >> 0;

    // Arguments
    b[26] = (Arguments[0] >> 24) & 255;
    b[27] = (Arguments[0] >> 16) & 255;
    b[28] = (Arguments[0] >> 8) & 255;
    b[29] = Arguments[0] & 255;

    b[30] = (Arguments[1] / 256) & 255;
    b[31] = (Arguments[1] % 256) & 255;
    b[32] = (Arguments[1] >> 24) & 255;
    b[33] = (Arguments[1] >> 16) & 255;

    b[34] = (Arguments[2] >> 24) & 255;
    b[35] = (Arguments[2] >> 16) & 255;
    b[36] = (Arguments[2] >> 8) & 255;
    b[37] = Arguments[2] & 255;

    // URL参数SM3结果
    b[38] = url_search_params_list[21];
    b[39] = url_search_params_list[22];

    // 后缀SM3结果
    b[40] = cus[21];
    b[41] = cus[22];

    // UA处理结果
    b[42] = ua[23];
    b[43] = ua[24];

    // 3次加密结束时间
    b[44] = (b[10] >> 24) & 255;
    b[45] = (b[10] >> 16) & 255;
    b[46] = (b[10] >> 8) & 255;
    b[47] = b[10] & 255;
    b[48] = b[8];
    b[49] = (b[10] / 256 / 256 / 256 / 256) >> 0;
    b[50] = (b[10] / 256 / 256 / 256 / 256 / 256) >> 0;

    // aid & pageId
    b[51] = b[15]['pageId'];
    b[52] = (b[15]['pageId'] >> 24) & 255;
    b[53] = (b[15]['pageId'] >> 16) & 255;
    b[54] = (b[15]['pageId'] >> 8) & 255;
    b[55] = b[15]['pageId'] & 255;

    b[56] = b[15]['aid'];
    b[57] = b[15]['aid'] & 255;
    b[58] = (b[15]['aid'] >> 8) & 255;
    b[59] = (b[15]['aid'] >> 16) & 255;
    b[60] = (b[15]['aid'] >> 24) & 255;

    // 窗口环境
    let window_env_list = [];
    for (let index = 0; index < window_env_str.length; index++) {
        window_env_list.push(window_env_str.charCodeAt(index));
    }
    b[64] = window_env_list.length;
    b[65] = b[64] & 255;
    b[66] = (b[64] >> 8) & 255;

    b[69] = [].length;
    b[70] = b[69] & 255;
    b[71] = (b[69] >> 8) & 255;

    // XOR校验位
    b[72] = b[18] ^ b[20] ^ b[26] ^ b[30] ^ b[38] ^ b[40] ^ b[42] ^ b[21] ^ b[27] ^ b[31] ^ b[35] ^ b[39] ^ b[41] ^ b[43] ^ b[22] ^
        b[28] ^ b[32] ^ b[36] ^ b[23] ^ b[29] ^ b[33] ^ b[37] ^ b[44] ^ b[45] ^ b[46] ^ b[47] ^ b[48] ^ b[49] ^ b[50] ^ b[24] ^
        b[25] ^ b[52] ^ b[53] ^ b[54] ^ b[55] ^ b[57] ^ b[58] ^ b[59] ^ b[60] ^ b[65] ^ b[66] ^ b[70] ^ b[71];

    let bb = [
        b[18], b[20], b[52], b[26], b[30], b[34], b[58], b[38], b[40], b[53], b[42], b[21], b[27], b[54], b[55], b[31],
        b[35], b[57], b[39], b[41], b[43], b[22], b[28], b[32], b[60], b[36], b[23], b[29], b[33], b[37], b[44], b[45],
        b[59], b[46], b[47], b[48], b[49], b[50], b[24], b[25], b[65], b[66], b[70], b[71]
    ];
    bb = bb.concat(window_env_list).concat(b[72]);
    return rc4_encrypt(String.fromCharCode.apply(null, bb), String.fromCharCode.apply(null, [121]));
}

/**
 * 生成随机前缀
 */
function generate_random_str() {
    let random_str_list = [];
    random_str_list = random_str_list.concat(gener_random(Math.random() * 10000, [3, 45]));
    random_str_list = random_str_list.concat(gener_random(Math.random() * 10000, [1, 0]));
    random_str_list = random_str_list.concat(gener_random(Math.random() * 10000, [1, 5]));
    return String.fromCharCode.apply(null, random_str_list);
}

/**
 * 主入口: 生成完整的 a_bogus 参数
 */
function generate_a_bogus(url_search_params, user_agent, options = {}) {
    let result_str = generate_random_str() + generate_a_bogus_custom(
        url_search_params,
        user_agent,
        options
    );
    return result_encrypt(result_str, "s4") + "=";
}

// 命令行调用
if (require.main === module) {
    const args = process.argv.slice(2);
    if (args.length < 2) {
        console.error('用法: node generate_abogus.js <url_query_string> <user_agent> [aid]');
        process.exit(1);
    }

    const url_params = args[0];
    const user_agent = args[1];
    const aid = args[2] ? parseInt(args[2]) : 2503;

    const a_bogus = generate_a_bogus(url_params, user_agent, { aid });
    // 输出JSON格式，方便Python解析
    console.log(JSON.stringify({ a_bogus }));
}

module.exports = { generate_a_bogus };
