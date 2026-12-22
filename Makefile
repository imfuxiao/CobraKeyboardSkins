.PHONY: all clean build solid

JSONNET ?= jrsonnet
PYTHON ?= python3
export JSONNET

# Jsonnet 编译型皮肤（含子目录 Makefile）
JSONNET_SKINS = default numeric sbxlm46 hamster T9 cangjie zhuyin 胭云 莫吉托 彩虹 Gboard Noctua
# 纯 YAML 皮肤（源码直接维护 config.yaml、light/、dark/，无子目录 Makefile）
YAML_SKINS = 石墨玻璃 暮紫玻璃 拾光 风平 云朵抓抓乐 月虹 听雨 Macintosh Matrix Circuit 星萤喵语
SKINS = $(JSONNET_SKINS) $(YAML_SKINS)
# 支持 GRADIENT 参数（iOS 渐变/系统底版 vs 纯色/Android 版）的皮肤，其余皮肤两个版本完全相同
GRADIENT_SKINS = 胭云 莫吉托 彩虹 Gboard Noctua

define PACKAGE_YAML_SKINS
import fnmatch, os, sys, zipfile

out_dir = sys.argv[1]
exclude_dirs = {".git", "build", "Tests", "scripts", "资料"}
exclude_files = (
    "*.cskin",
    "*.zip",
    "*.hskin",
    "*.orig",
    "preview_*.png",
    "baidu_layout.json",
    "Test*",
)

for skin in sys.argv[2:]:
    if not os.path.isfile(os.path.join(skin, "config.yaml")):
        sys.exit(f"Error: missing {skin}/config.yaml")
    out_file = os.path.join(out_dir, f"{skin}.cskin")
    print(f"Packaging {out_file}")
    with zipfile.ZipFile(out_file, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(skin):
            dirs[:] = sorted(
                d
                for d in dirs
                if not d.startswith(".")
                and d not in exclude_dirs
                and not fnmatch.fnmatch(d, "Test*")
            )
            for fn in sorted(files):
                if fn.startswith(".") or any(
                    fnmatch.fnmatch(fn, pat) for pat in exclude_files
                ):
                    continue
                full = os.path.join(root, fn)
                arcname = os.path.relpath(full, ".").replace(os.sep, "/")
                zf.write(full, arcname)
endef
export PACKAGE_YAML_SKINS

# 渐变背景版，产物在 build/
build:
	@echo "Building the project..."
	@for s in $(JSONNET_SKINS); do $(MAKE) -C "$$s" || exit 1; done
	rm -rf build && mkdir -p build/
	@for s in $(JSONNET_SKINS); do cp -r "$$s"/build/*.cskin build/ || exit 1; done
	@$(PYTHON) -c "$$PACKAGE_YAML_SKINS" build $(YAML_SKINS)

# 纯色背景（无渐变）版，产物在 build-solid/。皮肤名与渐变版相同，可直接替换
solid:
	@echo "Building the project (solid background)..."
	@for s in $(JSONNET_SKINS); do \
		case " $(GRADIENT_SKINS) " in \
			*" $$s "*) $(MAKE) -C "$$s" GRADIENT=false || exit 1;; \
			*) $(MAKE) -C "$$s" || exit 1;; \
		esac; \
	done
	rm -rf build-solid && mkdir -p build-solid/
	@for s in $(JSONNET_SKINS); do cp -r "$$s"/build/*.cskin build-solid/ || exit 1; done
	@$(PYTHON) -c "$$PACKAGE_YAML_SKINS" build-solid $(YAML_SKINS)

clean:
	@echo "Cleaning the project..."
	@for s in $(JSONNET_SKINS); do $(MAKE) -C "$$s" clean || exit 1; done
	rm -rf build build-solid

all: build
