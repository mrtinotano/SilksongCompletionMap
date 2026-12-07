import UnityPy, warnings
warnings.filterwarnings("ignore")
UnityPy.config.FALLBACK_UNITY_VERSION="6000.0.50f1"
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
G=r"C:/Program Files (x86)/Steam/steamapps/common/Hollow Knight Silksong/"
AA=G+"Hollow Knight Silksong_Data/StreamingAssets/aa/StandaloneWindows64/"
SC=AA+"scenes_scenes_scenes/"
gen=TypeTreeGenerator("6000.0.50f1"); gen.load_local_game(G)
def load(*files):
    env=UnityPy.load(AA+"94696d22b6ed0a74097d1bd58feb4dce_monoscripts.bundle",*files)
    env.typetree_generator=gen
    return env
def cls(o):
    try: return o.read(check_read=False).m_Script.read().m_ClassName
    except Exception: return None
